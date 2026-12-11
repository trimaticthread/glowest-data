# -*- coding: utf-8 -*-
"""Yeni fotograf kaynagi indirir -> kaynak/ klasoru.

Indirdikten sonra tek yapman gereken:  python analiz/2_foto.py
Eslestirici kaynak/ icindeki her dosyayi otomatik gorur.

Kullanim
    python analiz/3_kaynak_indir.py                 # listedeki hepsini dene
    python analiz/3_kaynak_indir.py rossmann        # yalnizca birini
    python analiz/3_kaynak_indir.py --shopify https://falanca.com  ad

Iki kaynak tipi
    sitemap : XML site haritasi. Icinde <image:loc> varsa fotograf hazir gelir.
    shopify : /products.json ucu. Shopify kullanan her magazada calisir
              (Korendy boyle alinmisti). Marka + tam ad + fotograf verir.
"""
import sys, os, json, time, gzip, io, re
import urllib.request, urllib.error

KLASOR = 'kaynak'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/126.0 Safari/537.36')

# ---- denenebilecek kaynaklar -------------------------------------------------
# OKU-BENI'ye gore Rossmann site haritasi acik ama denenmemis.
# 'auto' = once /products.json (Shopify) dene, olmazsa /sitemap.xml
# Adresler MARKA OZETI.csv'deki "Nereye bakilir" sutunundan alindi.
KAYNAKLAR = {
    # magazalar - tek seferde cok marka
    'rossmann':      ('auto', 'https://www.rossmann.com.tr'),
    'dermoeczanem':  ('auto', 'https://www.dermoeczanem.com'),
    'korendy':       ('shopify', 'https://korendy.com.tr'),
    # marka siteleri - eksigin buyuk kismi burada
    'clinique':      ('auto', 'https://www.clinique.com.tr'),
    'theordinary':   ('auto', 'https://theordinary.com'),
    'deciem':        ('auto', 'https://deciem.com'),
    'medik8':        ('auto', 'https://www.medik8.com'),
    'isntree':       ('auto', 'https://isntree.com'),
    'maruderm':      ('auto', 'https://maruderm.com'),
    'cosmed':        ('auto', 'https://www.cosmed.com.tr'),
    'lamer':         ('auto', 'https://www.cremedelamer.com.tr'),
    'bioderma':      ('auto', 'https://www.bioderma.com.tr'),
    'larocheposay':  ('auto', 'https://www.laroche-posay.com.tr'),
    'avene':         ('auto', 'https://www.eau-thermale-avene.com.tr'),
    'lorealparis':   ('auto', 'https://www.loreal-paris.com.tr'),
    'garnier':       ('auto', 'https://www.garnier.com.tr'),
    'vichy':         ('auto', 'https://www.vichy.com.tr'),
    'yvesrocher':    ('auto', 'https://www.yvesrocher.com.tr'),
    'creamco':       ('shopify', 'https://creamco.com.tr'),
    'wiwify':        ('shopify', 'https://wiwify.com'),
    'reshlab':       ('shopify', 'https://reshlab.com'),
    'dermafactory':  ('shopify', 'https://www.dermafactory.net'),
    'yvesrocher2':   ('sitemap', 'https://www.yvesrocher.com.tr/sitemap.xml'),
    'miaklinika':    ('sitemap', 'https://miaklinika.com/sitemap.xml'),
    'yvesrocherfr':  ('sitemap', 'https://www.yves-rocher.fr/sitemap.xml'),
    'deciemshop':    ('shopify', 'https://deciem.com'),
}


def getir(url, deneme=3):
    for i in range(deneme):
        try:
            # Bazi magazalar (yvesrocher, procsin) sade UA ile 403/404 doner;
            # tarayicinin gonderdigi Sec-Fetch/Accept basliklari sart.
            r = urllib.request.Request(url, headers={
                'User-Agent': UA,
                'Accept': ('text/html,application/xhtml+xml,application/xml;q=0.9,'
                           'image/avif,image/webp,*/*;q=0.8'),
                'Accept-Language': 'tr-TR,tr;q=0.9,en-US;q=0.8',
                'Sec-Fetch-Dest': 'document', 'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none', 'Upgrade-Insecure-Requests': '1'})
            with urllib.request.urlopen(r, timeout=45) as f:
                ham = f.read()
            if ham[:2] == b'\x1f\x8b':
                ham = gzip.decompress(ham)
            return ham
        except urllib.error.HTTPError as e:
            print('    HTTP %s  %s' % (e.code, url))
            if e.code in (403, 404, 401):
                return None
        except Exception as e:
            print('    hata: %s' % e)
        time.sleep(1.5 * (i + 1))
    return None


# ------------------------------------------------------------------- sitemap
def sitemap_indir(ad, url):
    """Site haritasini (gerekirse index'i acarak) toplayip tek XML yazar."""
    ham = getir(url)
    if not ham:
        return 0
    metin = ham.decode('utf-8', 'replace')
    alt = re.findall(r'<sitemap>.*?<loc>(.*?)</loc>.*?</sitemap>', metin, re.S)
    parcalar = []
    if alt:
        urun_haritalari = [u for u in alt if re.search(r'product|urun', u, re.I)] or alt
        print('    %d alt harita (%d tanesi urun)' % (len(alt), len(urun_haritalari)))
        for i, u in enumerate(urun_haritalari, 1):
            print('      [%d/%d] %s' % (i, len(urun_haritalari), u.split('/')[-1]))
            h = getir(u)
            if h:
                parcalar.append(h.decode('utf-8', 'replace'))
            time.sleep(0.6)
    else:
        parcalar.append(metin)

    urls = []
    for p in parcalar:
        urls += re.findall(r'<url>.*?</url>', p, re.S)
    if not urls:
        print('    urun adresi bulunamadi')
        return 0
    resimli = sum(1 for u in urls if '<image:loc>' in u)
    yol = os.path.join(KLASOR, ad + '.xml')
    with io.open(yol, 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n')
        f.write('\n'.join(urls))
        f.write('\n</urlset>\n')
    print('    -> %s   %d adres, %d tanesinde fotograf' % (yol, len(urls), resimli))
    if not resimli:
        print('    NOT: sitemap fotograf tasimiyor. Sayfalardan og:image cekmek gerekir.')
    return len(urls)


# ------------------------------------------------------------------- shopify
def shopify_indir(ad, kok):
    """/products.json sayfa sayfa. Shopify kullanan her magazada calisir."""
    kok = kok.rstrip('/')
    yol = os.path.join(KLASOR, ad + '.jsonl')
    toplam = 0
    with io.open(yol, 'w', encoding='utf-8') as f:
        for sayfa in range(1, 60):
            u = '%s/products.json?limit=250&page=%d' % (kok, sayfa)
            ham = getir(u, deneme=2)
            if not ham:
                break
            try:
                d = json.loads(ham.decode('utf-8', 'replace'))
            except Exception:
                print('    JSON degil - Shopify olmayabilir')
                break
            urunler = d.get('products', [])
            if not urunler:
                break
            for p in urunler:
                p['_store'] = kok
            f.write(json.dumps({'products': urunler}, ensure_ascii=False) + '\n')
            toplam += len(urunler)
            print('      sayfa %d  (+%d, toplam %d)' % (sayfa, len(urunler), toplam))
            time.sleep(0.7)
    if toplam:
        print('    -> %s   %d urun' % (yol, toplam))
    else:
        os.path.exists(yol) and os.remove(yol)
        print('    urun alinamadi')
    return toplam


def calistir(ad, tip, url):
    print('\n== %s (%s)\n   %s' % (ad, tip, url))
    if tip == 'shopify':
        return shopify_indir(ad, url)
    if tip == 'sitemap':
        return sitemap_indir(ad, url)
    # auto: once Shopify ucu, olmazsa site haritasi
    n = shopify_indir(ad, url)
    if n:
        return n
    print('    Shopify degil - site haritasi deneniyor')
    return sitemap_indir(ad, url.rstrip('/') + '/sitemap.xml')


def main():
    os.makedirs(KLASOR, exist_ok=True)
    a = sys.argv[1:]
    if a and a[0] in ('--shopify', '--sitemap', '--auto'):
        tip = a[0][2:]
        url = a[1]
        ad = a[2] if len(a) > 2 else re.sub(r'[^a-z0-9]+', '', url.split('//')[-1].split('/')[0])
        calistir(ad, tip, url)
        return
    secili = {k: v for k, v in KAYNAKLAR.items() if not a or k in a}
    if not secili:
        print('Bilinen kaynaklar:', ', '.join(KAYNAKLAR))
        return
    for ad, (tip, url) in secili.items():
        try:
            calistir(ad, tip, url)
        except KeyboardInterrupt:
            raise
        except Exception as e:
            print('    ATLANDI: %s' % e)
    print('\nBitti. Simdi:  python analiz/2_foto.py')


if __name__ == '__main__':
    main()
