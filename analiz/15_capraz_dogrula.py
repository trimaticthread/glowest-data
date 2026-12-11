# -*- coding: utf-8 -*-
"""Bagimsiz capraz dogrulama: urunu aratip baska sitelerin gorseliyle karsilastirir.

Simdiye kadarki dogrulama "kaynak sitenin kendi fotografi, urun adiyla tutuyor mu"
seklindeydi. Bu betik farkli bir soru soruyor: BASKA siteler ayni urun icin ayni
gorseli mi gosteriyor?

Akis
  1 "marka + urun adi" aranir (DuckDuckGo HTML; Google bu ortamdan kapali)
  2 cikan ilk sonuclarin sayfalari acilir, og:image etiketi okunur
  3 o gorseller indirilip algisal parmak izi (dHash + aHash) cikarilir
  4 bizim sectigimiz fotografin parmak iziyle karsilastirilir

Sonuc
  DOGRULANDI  bagimsiz en az bir sitede ayni gorsel bulundu
  BENZER      yakin ama birebir degil (ayni urun, farkli cekim olabilir)
  TEYITSIZ    hicbir bagimsiz gorsel tutmadi -> gozle bakilmali
  ARAMA YOK   arama sonuc vermedi

    python analiz/15_capraz_dogrula.py            hepsini dene
    python analiz/15_capraz_dogrula.py 80         ilk 80 urun (deneme)
    python analiz/15_capraz_dogrula.py --kalan    daha once bakilmayanlar
"""
import sys, os, io, re, json, time, html, urllib.request, urllib.parse
import concurrent.futures as cf
from PIL import Image

sys.path.insert(0, 'analiz')

KLASOR = 'fotograflar'
CIKTI = 'analiz/capraz_dogrulama.json'
UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'),
      'Accept': 'text/html,application/xhtml+xml,image/*,*/*;q=0.8',
      'Accept-Language': 'tr-TR,tr;q=0.9,en;q=0.8'}
OG = re.compile(r'<meta[^>]+(?:property|name)\s*=\s*["\'](?:og:image(?::secure_url)?|twitter:image)["\']'
                r'[^>]+content\s*=\s*["\']([^"\']+)["\']', re.I)
OG2 = re.compile(r'<meta[^>]+content\s*=\s*["\']([^"\']+)["\'][^>]+(?:property|name)\s*=\s*'
                 r'["\'](?:og:image(?::secure_url)?|twitter:image)["\']', re.I)

# arama sonuclarinda ise yaramayan alanlar
ELE = ('youtube.', 'facebook.', 'instagram.', 'pinterest.', 'twitter.', 'x.com',
       'ekşi', 'eksisozluk', 'wikipedia.', 'reddit.', 'shopier.', 'sahibinden.')


def getir(u, n=400000, zaman=20):
    try:
        r = urllib.request.Request(u, headers=UA)
        with urllib.request.urlopen(r, timeout=zaman) as f:
            return f.read(n)
    except Exception:
        return None


import threading, random
_kilit = threading.Semaphore(2)      # es zamanli arama sayisi
_son = [0.0]
_slk = threading.Lock()


def _bekle(en_az=1.4):
    """Aramalar arasi asgari bosluk - hiz sinirina takilmamak icin."""
    with _slk:
        gecen = time.time() - _son[0]
        if gecen < en_az:
            time.sleep(en_az - gecen + random.uniform(0, 0.5))
        _son[0] = time.time()


def ara(sorgu, adet=6, deneme=3):
    """DuckDuckGo HTML arama -> sonuc adresleri."""
    h = ''
    for i in range(deneme):
        _bekle()
        u = 'https://html.duckduckgo.com/html/?q=' + urllib.parse.quote(sorgu)
        ham = getir(u, 500000, 30)
        if ham:
            h = ham.decode('utf-8', 'replace')
            if 'result__a' in h:
                break
            if 'anomaly' in h.lower() or 'blocked' in h.lower():
                time.sleep(6 + 4 * i)
                continue
        time.sleep(2.5 + 2 * i)
    if 'result__a' not in h:
        return []
    ham_linkler = re.findall(r'class="result__a"[^>]*href="([^"]+)"', h)
    out = []
    for l in ham_linkler:
        l = html.unescape(l)
        if l.startswith('//duckduckgo.com/l/'):
            m = re.search(r'uddg=([^&]+)', l)
            if m:
                l = urllib.parse.unquote(m.group(1))
        if not l.startswith('http'):
            continue
        if any(e in l.lower() for e in ELE):
            continue
        out.append(l)
        if len(out) >= adet:
            break
    return out


def og_image(url):
    ham = getir(url)
    if not ham:
        return None
    h = ham.decode('utf-8', 'replace')
    m = OG.search(h) or OG2.search(h)
    if not m:
        return None
    u = html.unescape(m.group(1)).strip()
    if u.startswith('//'):
        u = 'https:' + u
    if not u.startswith('http'):
        return None
    return u


# ---------------------------------------------------------------- parmak izi
def gri(im, en, boy):
    return im.convert('L').resize((en, boy), Image.LANCZOS)


def dhash(im, k=8):
    p = list(gri(im, k + 1, k).getdata())
    bit = 0
    for y in range(k):
        for x in range(k):
            i = y * (k + 1) + x
            bit = (bit << 1) | (1 if p[i] > p[i + 1] else 0)
    return bit


def ahash(im, k=8):
    p = list(gri(im, k, k).getdata())
    ort = sum(p) / len(p)
    bit = 0
    for v in p:
        bit = (bit << 1) | (1 if v > ort else 0)
    return bit


def mesafe(a, b):
    return bin(a ^ b).count('1')


def izler(ham_bayt):
    try:
        im = Image.open(io.BytesIO(ham_bayt))
        im.load()
        return dhash(im), ahash(im)
    except Exception:
        return None


def dosya_izi(pid):
    yol = os.path.join(KLASOR, pid + '.webp')
    if not os.path.exists(yol):
        return None
    try:
        im = Image.open(yol)
        im.load()
        return dhash(im), ahash(im)
    except Exception:
        return None


# ------------------------------------------------------------------- ana is
def urun_kontrol(x):
    pid = x['id']
    biz = dosya_izi(pid)
    if not biz:
        return pid, {'sonuc': 'FOTOGRAF YOK'}
    sorgu = ('%s %s' % (x['marka'], x['ad'])).strip()
    sayfalar = ara(sorgu)
    if not sayfalar:
        return pid, {'sonuc': 'ARAMA YOK', 'sorgu': sorgu}

    enyakin, enyakin_kaynak, bulunan = 99, '', []
    for s in sayfalar[:5]:
        img = og_image(s)
        if not img:
            continue
        ham = getir(img, 3000000)
        if not ham:
            continue
        iz = izler(ham)
        if not iz:
            continue
        d = min(mesafe(biz[0], iz[0]), mesafe(biz[1], iz[1]))
        bulunan.append({'site': s.split('/')[2], 'gorsel': img, 'fark': d})
        if d < enyakin:
            enyakin, enyakin_kaynak = d, s.split('/')[2]
        if d <= 4:
            break
        time.sleep(0.15)

    if not bulunan:
        return pid, {'sonuc': 'GORSEL YOK', 'sorgu': sorgu, 'sayfa': len(sayfalar)}
    if enyakin <= 6:
        sonuc = 'DOGRULANDI'
    elif enyakin <= 14:
        sonuc = 'BENZER'
    else:
        sonuc = 'TEYITSIZ'
    return pid, {'sonuc': sonuc, 'fark': enyakin, 'kaynak': enyakin_kaynak,
                 'sorgu': sorgu, 'bulunan': sorted(bulunan, key=lambda b: b['fark'])[:3]}


def main():
    d = json.load(open('analiz/yeni_fotograflar.json', encoding='utf-8'))
    try:
        onceki = json.load(open(CIKTI, encoding='utf-8'))
    except Exception:
        onceki = {}

    if '--kalan' in sys.argv:
        d = [x for x in d if x['id'] not in onceki]
    sinir = next((int(a) for a in sys.argv[1:] if a.isdigit()), None)
    if sinir:
        d = d[:sinir]
    print('capraz dogrulanacak urun: %d\n' % len(d))

    n = 0
    from collections import Counter
    say = Counter()
    with cf.ThreadPoolExecutor(3) as ex:
        for pid, r in ex.map(urun_kontrol, d):
            onceki[pid] = r
            say[r['sonuc']] += 1
            n += 1
            if n % 25 == 0 or n == len(d):
                print('  %d/%d  %s' % (n, len(d), dict(say)))
                json.dump(onceki, open(CIKTI, 'w', encoding='utf-8'),
                          ensure_ascii=False, indent=1)

    json.dump(onceki, open(CIKTI, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\nSONUC')
    for k in ['DOGRULANDI', 'BENZER', 'TEYITSIZ', 'GORSEL YOK', 'ARAMA YOK', 'FOTOGRAF YOK']:
        if say[k]:
            print('  %-13s %4d' % (k, say[k]))
    print('\n-> %s' % CIKTI)


if __name__ == '__main__':
    main()
