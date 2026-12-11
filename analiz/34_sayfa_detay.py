# -*- coding: utf-8 -*-
"""Eslesen kaynak sayfalarindan detay metni cikarir.

Fotograf eslestirmesi her urun icin bir KAYNAK SAYFA adresi de birakti
(yeni_fotograflar.json -> urun_url). O sayfalar bugune kadar hic okunmadi;
oysa Turk kozmetik sitelerinin cogu "Nasil Kullanilir", "Icindekiler",
"Urun Aciklamasi" basliklarini duz metin olarak tasiyor.

Bu betik o sayfalari gezip:
    aciklama    - urunun ne ise yaradigi
    kullanim    - nasil kullanilacagi
    icindekiler - INCI listesi
    ozellik     - one cikan maddeler
cikarir ve analiz/detaylar.json'a isler. Var olan bilgiyi EZMEZ, yalnizca
bos alanlari doldurur.

    python analiz/34_sayfa_detay.py [adet]
    python analiz/34_sayfa_detay.py --hepsi
"""
import sys, os, json, re, html, time, random
import urllib.request, urllib.error
import concurrent.futures as cf

sys.path.insert(0, 'analiz')

DETAY = 'analiz/detaylar.json'
UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'),
      'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
      'Accept-Language': 'tr-TR,tr;q=0.9,en;q=0.8'}

# Baslik kaliplari - site site degisiyor, hepsini birden ariyoruz
BASLIK = {
    'kullanim': r'(nasil\s*kullanilir|kullanim\s*(sekli|onerisi|talimati)?|how\s*to\s*use|uygulama)',
    'icindekiler': r'(icindekiler|icerik(ler)?|inci|ingredients|bilesenler)',
    'ozellik': r'(one\s*cikan\s*ozellikler|ozellikler|faydalari|features|benefits)',
    'aciklama': r'(urun\s*aciklamasi|aciklama|urun\s*bilgisi|description|urun\s*hakkinda)',
    'kimler': r'(kimler\s*icin\s*uygun\??|kimler\s*kullanabilir|kimler\s*icin)',
}

# Metnin icine karisan magaza spec tablosu / gezinti metni buradan kesilir.
# Magazalar bu basliklari aciklamanin hemen ardina yapistiriyor; kartta
# "Cinsiyet Notr (Unisex) Yas Araligi Yetiskinler" gibi bir sey gorunmesin.
KES = re.compile(
    r'(kimler\s*icin\s*uygun|kategori\s|cinsiyet\s|yas\s*araligi|'
    r'urun\s*bilesimi|urun\s*adi\s*:|urun\s*markasi\s*:|urun\s*boyutu\s*:|'
    r'ozet\s*bilgi\s*:|barkod|marka\s*:|stok\s*kodu|mense|'
    r'icerige\s*gore\s*guzellik|cilt\s*sorunu|urun\s*tipi|hacim\s*:|'
    r'urun\s*aciklamasi)', re.I)


def kirp(metin, en_az=25):
    """Spec tablosu baslayinca metni kes; cok kisa kaliyorsa hic alma."""
    if not metin:
        return ''
    m = KES.search(sade(metin))
    if m:
        if m.start() < en_az:
            return ''
        metin = metin[:m.start()].rstrip(' .,;-')
    return metin.strip()

BITIR = re.compile(
    r'^(yorumlar|degerlendirme|benzer\s*urunler|taksit|kargo|iade|satici|'
    r'sepete\s*ekle|fiyat|marka|stok|paylas|kategoriler|bunlari\s*da|'
    r'reviews|shipping|returns)\b', re.I)

INCI_IPUCU = re.compile(
    r'\b(aqua|water|glycerin|butylene glycol|propanediol|dimethicone|phenoxyethanol|'
    r'niacinamide|sodium hyaluronate|cetearyl alcohol|parfum|fragrance|tocopherol|'
    r'caprylic|xanthan gum|citric acid)\b', re.I)

TR = {u'ı': 'i', u'İ': 'i', u'ş': 's', u'Ş': 's', u'ğ': 'g', u'Ğ': 'g',
      u'ü': 'u', u'Ü': 'u', u'ö': 'o', u'Ö': 'o', u'ç': 'c', u'Ç': 'c'}


def sade(s):
    return ''.join(TR.get(c, c) for c in (s or '')).lower()


def cek(url):
    r = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(r, timeout=30) as f:
        ham = f.read(900000)
    try:
        return ham.decode('utf-8')
    except UnicodeDecodeError:
        return ham.decode('utf-8', 'replace')


def satirlar(h):
    t = re.sub(r'<(script|style|noscript)[^>]*>.*?</\1>', ' ', h, flags=re.S | re.I)
    t = re.sub(r'<(br|/p|/div|/li|/h\d|/tr|/td|/section)[^>]*>', '\n', t, flags=re.I)
    t = re.sub(r'<[^>]+>', '\n', t)
    t = html.unescape(t).replace('\xa0', ' ')
    out = []
    for l in t.split('\n'):
        l = ' '.join(l.split())
        if l and l not in out[-3:]:
            out.append(l)
    return out


def jsonld_aciklama(h):
    """Cogu magaza urun aciklamasini JSON-LD icinde de yayinliyor."""
    for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>',
                         h, re.S | re.I):
        try:
            d = json.loads(m.group(1).strip())
        except Exception:
            continue
        yigin = d if isinstance(d, list) else [d]
        while yigin:
            x = yigin.pop()
            if isinstance(x, list):
                yigin.extend(x); continue
            if not isinstance(x, dict):
                continue
            if '@graph' in x:
                yigin.extend(x['@graph'] if isinstance(x['@graph'], list) else [x['@graph']])
            if str(x.get('@type', '')).lower() == 'product' and x.get('description'):
                a = ' '.join(html.unescape(str(x['description'])).split())
                a = re.sub(r'<[^>]+>', ' ', a)
                if len(a) > 40:
                    return ' '.join(a.split())[:900]
    return ''


def bolum_bul(sat, kalip, azami=14):
    """Baslikla eslesen satiri bulup altindaki metni toplar."""
    re_bas = re.compile(r'^\W*' + kalip + r'\W*:?\s*$', re.I)
    re_ici = re.compile(r'^\W*' + kalip + r'\W*:\s*(.+)$', re.I)
    for i, l in enumerate(sat):
        d = sade(l)
        m = re_ici.match(d)
        if m and len(m.group(1)) > 15:
            return [l.split(':', 1)[1].strip()]
        if not re_bas.match(d) or len(l) > 60:
            continue
        govde = []
        for j in range(i + 1, min(i + 1 + azami, len(sat))):
            n = sat[j]
            if BITIR.match(sade(n)):
                break
            if any(re.match(r'^\W*' + k + r'\W*:?\s*$', sade(n), re.I)
                   for k in BASLIK.values()):
                break
            if len(n) < 3:
                continue
            govde.append(n)
        if govde:
            return govde
    return []


def inci_bul(sat):
    for l in sat:
        if l.count(',') >= 5 and INCI_IPUCU.search(l):
            ham = [x.strip(' .') for x in re.split(r'[,;]', l)]
            liste = [x for x in ham if 1 < len(x) < 90]
            if len(liste) >= 5:
                return liste[:80]
    return []


def isle(t):
    pid, url = t
    time.sleep(random.uniform(0.2, 0.7))
    try:
        h = cek(url)
    except Exception as e:
        return pid, None, type(e).__name__
    sat = satirlar(h)
    r = {}
    k = kirp(' '.join(bolum_bul(sat, BASLIK['kullanim'])))
    if len(k) > 20:
        r['kullanim'] = k[:900]
    km = kirp(' '.join(bolum_bul(sat, BASLIK['kimler'], azami=4)))
    if len(km) > 10:
        r['kimler'] = km[:400]
    o = bolum_bul(sat, BASLIK['ozellik'])
    if o:
        r['ozellik'] = [x for x in o if 8 < len(x) < 220][:6]
    ic = inci_bul(sat)
    if not ic:
        ib = bolum_bul(sat, BASLIK['icindekiler'], azami=6)
        ic = inci_bul(ib)
    if ic:
        r['icindekiler'] = ic
    a = jsonld_aciklama(h)
    if not a:
        ab = bolum_bul(sat, BASLIK['aciklama'], azami=6)
        if ab:
            a = ' '.join(ab)[:900]
    a = kirp(a, en_az=40)
    if len(a) > 40:
        r['aciklama'] = a
    return pid, r, None


def main():
    argv = [x for x in sys.argv[1:] if not x.startswith('--')]
    adet = int(argv[0]) if argv else (10000 if '--hepsi' in sys.argv else 250)

    y = json.load(open('analiz/yeni_fotograflar.json', encoding='utf-8'))
    try:
        det = json.load(open(DETAY, encoding='utf-8'))
    except Exception:
        det = {}

    isler = []
    for x in y:
        u = x.get('urun_url') or ''
        if not u.startswith('http') or u == x.get('foto'):
            continue          # dogrudan gorsel adresi, sayfa degil
        d = det.get(x['id']) or {}
        if d.get('kullanim') and d.get('icindekiler') and d.get('aciklama'):
            continue          # zaten dolu
        isler.append((x['id'], u))
    isler = isler[:adet]
    print('okunacak sayfa: %d' % len(isler))
    if not isler:
        return 0

    n, bulunan, hata = 0, 0, 0
    ekleme = {'kullanim': 0, 'icindekiler': 0, 'aciklama': 0, 'ozellik': 0, 'kimler': 0}
    with cf.ThreadPoolExecutor(6) as ex:
        for pid, r, h in ex.map(isle, isler):
            n += 1
            if h:
                hata += 1
            elif r:
                d = det.setdefault(pid, {})
                yazildi = False
                for k, v in r.items():
                    if not d.get(k):
                        d[k] = v
                        ekleme[k] = ekleme.get(k, 0) + 1
                        yazildi = True
                if yazildi:
                    bulunan += 1
                    d.setdefault('kaynak_sayfa', dict(isler).get(pid, ''))
            if n % 50 == 0 or n == len(isler):
                print('  %d/%d  zenginlesen %d  hata %d' % (n, len(isler), bulunan, hata))

    json.dump(det, open(DETAY, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\nzenginlesen urun: %d   hata: %d' % (bulunan, hata))
    for k, v in ekleme.items():
        print('   +%-14s %d' % (k, v))
    print('-> %s' % DETAY)
    return 0


if __name__ == '__main__':
    sys.exit(main())
