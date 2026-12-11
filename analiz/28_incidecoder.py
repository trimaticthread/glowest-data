# -*- coding: utf-8 -*-
"""incidecoder.com uzerinden urun fotografi + INCI listesi.

Arama sayfasi duz HTML dondurur:
    <a href="/products/SLUG" class="klavika simpletextlistitem">AD</a>
Urun sayfasinda on yuz fotografi incidecoder-content adresinde durur.

Eslesme, ad orten-token puani ile secilir; sayilar (SPF 30, %10, 50 ml)
iki tarafta da tutmak zorundadir - yanlis varyantin fotografini almamak icin.

    python analiz/28_incidecoder.py [adet]

Cikti
    analiz/gorsel_bulgu.txt   "urun_id foto_adresi"
    analiz/incidecoder.json   {urun_id: {ad, slug, foto, inci[]}}
"""
import sys, os, io, json, re, time, random, unicodedata, html as _html
import urllib.request, urllib.parse
import concurrent.futures as cf

BULGU = 'analiz/gorsel_bulgu.txt'
KUYRUK = 'analiz/kuyruk_ascii.json'
TAM = 'analiz/sorgular.json'
CIKTI = 'analiz/incidecoder.json'

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36')
KOK = 'https://incidecoder.com'

BAG = re.compile(r'<a href="(/products/[^"]+)" class="klavika simpletextlistitem">([^<]*)</a>')
FOTO = re.compile(r'src="(https://incidecoder-content[^"]+?\.(?:jpe?g|png|webp))"')
INCI = re.compile(r'<a href="/ingredients/[^"]+"[^>]*>([^<]+)</a>')

DURAK = {'the', 'and', 'for', 'with', 'a', 'of', 'ml', 'gr', 'g', 'oz',
         'skin', 'new', 'plus'}


def sade(s):
    # arama sonucundaki adlar HTML kacisli gelir (L&#39;Oreal). Once cozulmezse
    # "39" bir sayi tokeni gibi gorunur ve sayi korumasi eslesmeyi sifirlar.
    s = _html.unescape(s or '')
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = s.lower().replace('&', ' ').replace('™', ' ')
    return re.sub(r'[^a-z0-9%+.]+', ' ', s)


def parcala(s):
    return [t for t in sade(s).split() if t and t not in DURAK]


def sayilar(toks):
    return {t for t in toks if any(c.isdigit() for c in t)}


def puan(bizim, onlarin):
    a, b = set(bizim), set(onlarin)
    if not a or not b:
        return 0.0
    # sayilar iki tarafta da tutmali
    sa, sb = sayilar(a), sayilar(b)
    if (sa - sb) or (sb - sa):
        return 0.0
    ortak = len(a & b)
    return ortak / float(len(a)) * 0.7 + ortak / float(len(b)) * 0.3


def cek(u, t=25):
    r = urllib.request.Request(u, headers={'User-Agent': UA,
                                           'Accept-Language': 'en-US,en;q=0.9'})
    with urllib.request.urlopen(r, timeout=t) as f:
        return f.read().decode('utf-8', 'replace')


def bul(sorgu, esik=0.55):
    h = cek(KOK + '/search/product?query=' + urllib.parse.quote(sorgu))
    bizim = parcala(sorgu)
    en, enp = None, 0.0
    for slug, ad in BAG.findall(h):
        p = puan(bizim, parcala(ad))
        if p > enp:
            en, enp = (slug, ad), p
    if not en or enp < esik:
        return None
    slug, ad = en
    p = cek(KOK + slug)
    m = FOTO.search(p)
    if not m:
        return None
    inci = []
    govde = p.split('id="ingredlist-short"')
    if len(govde) > 1:
        inci = [x.strip() for x in INCI.findall(govde[1][:9000])]
    return {'slug': slug, 'ad': ad.replace('&amp;', '&'), 'foto': m.group(1),
            'puan': round(enp, 3), 'inci': inci[:60]}


def yazilanlar():
    s = set()
    if os.path.exists(BULGU):
        for l in io.open(BULGU, encoding='utf-8'):
            p = l.split()
            if p:
                s.add(p[0][:8])
    return s


def main():
    adet = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    # kuyruk_ascii zaten yalniz fotografsiz urunleri tasir; daha once denenmis
    # olmasi tekrar denemeye engel degil (bulunan adres calismamis olabilir).
    kuyruk = json.load(open(KUYRUK))[:adet]
    print('incidecoder: %d urun' % len(kuyruk))
    if not kuyruk:
        return 0

    onek = {i[:8]: i for i in [x[0] for x in json.load(open(TAM, encoding='utf-8'))]}
    try:
        birikim = json.load(open(CIKTI, encoding='utf-8'))
    except Exception:
        birikim = {}

    satirlar, yok, hata = [], 0, 0

    def is_(t):
        pid, q = t
        time.sleep(random.uniform(0.2, 0.9))
        try:
            return pid, q, bul(q), ''
        except Exception as e:
            return pid, q, None, type(e).__name__

    with cf.ThreadPoolExecutor(4) as ex:
        for i, (pid, q, r, hat) in enumerate(ex.map(is_, kuyruk), 1):
            tam = onek.get(pid)
            if r and tam:
                satirlar.append('%s %s' % (tam, r['foto']))
                birikim[tam] = dict(r, sorgu=q)
            elif hat:
                hata += 1
            else:
                yok += 1
            if i % 25 == 0 or i == len(kuyruk):
                print('  %d/%d  bulunan %d  eslesmeyen %d  hata %d'
                      % (i, len(kuyruk), len(satirlar), yok, hata))

    if satirlar:
        with io.open(BULGU, 'a', encoding='utf-8') as f:
            f.write('\n'.join(satirlar) + '\n')
    json.dump(birikim, open(CIKTI, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('\nyazilan %d  eslesmeyen %d  hata %d' % (len(satirlar), yok, hata))
    print('-> %s  (toplam %d)' % (CIKTI, len(birikim)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
