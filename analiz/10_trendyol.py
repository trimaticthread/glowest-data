# -*- coding: utf-8 -*-
"""Trendyol'un 320 Turkce urun haritasini gezer, YALNIZCA katalogdaki
markalara ait adresleri saklar.

Trendyol'da ~346.000 urun var ve cogu giyim. Hepsini indirmek yerine her
haritayi bellekte suzup sadece marka gecen <url> bloklarini yaziyoruz;
sonuc dosyasi kucuk kaliyor ve eslestirme hizli calisiyor.

    python analiz/10_trendyol.py            hepsini gez
    python analiz/10_trendyol.py 40          ilk 40 haritayi gez (deneme)
"""
import sys, re, gzip, time, io, os
import urllib.request
sys.path.insert(0, 'analiz')
from ortak import load_catalog, fold

UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/126.0 Safari/537.36')}
INDEX = 'https://www.trendyol.com/sitemap_index.xml'
CIKTI = 'kaynak/trendyol.xml'


def getir(u, n=6000000, deneme=3):
    for i in range(deneme):
        try:
            r = urllib.request.Request(u, headers=UA)
            with urllib.request.urlopen(r, timeout=40) as f:
                b = f.read(n)
            if b[:2] == b'\x1f\x8b':
                b = gzip.decompress(b)
            return b.decode('utf-8', 'replace')
        except Exception:
            time.sleep(1.2 * (i + 1))
    return ''


def marka_desenleri():
    """Katalogdaki markalarin slug'ta gecebilecek yazimlari."""
    out = set()
    for p in load_catalog():
        f = fold(p['brand'])
        f = re.sub(r'[^a-z0-9 ]', ' ', f)
        parcalar = [x for x in f.split() if len(x) >= 3]
        if not parcalar:
            continue
        out.add('-'.join(parcalar))          # la-roche-posay
        out.add(''.join(parcalar))           # larocheposay
        if len(parcalar) > 1:
            out.add(parcalar[0])             # clinique, garnier...
        else:
            out.add(parcalar[0])
    # cok kisa / yaniltici olanlari at
    return {m for m in out if len(m) >= 4 and m not in {'paris', 'beauty', 'cream', 'pure'}}


def main():
    sinir = int(sys.argv[1]) if len(sys.argv) > 1 else None
    os.makedirs('kaynak', exist_ok=True)
    desen = marka_desenleri()
    print('%d marka deseni' % len(desen))

    t = getir(INDEX)
    alt = re.findall(r'<loc>([^<]+)</loc>', t)
    tr = [u for u in alt if re.match(r'https://www\.trendyol\.com/sitemap_products\d+\.xml$', u)]
    tr.sort(key=lambda u: int(re.search(r'(\d+)\.xml$', u).group(1)))
    if sinir:
        tr = tr[:sinir]
    print('%d Turkce urun haritasi gezilecek\n' % len(tr))

    URL_RE = re.compile(r'<url>.*?</url>', re.S)
    LOC_RE = re.compile(r'<loc>([^<]+)</loc>')
    tutulan, taranan = [], 0
    for i, u in enumerate(tr, 1):
        s = getir(u, 6000000, 2)
        if not s:
            continue
        for blok in URL_RE.findall(s):
            taranan += 1
            if 'image:loc' not in blok:
                continue
            m = LOC_RE.search(blok)
            if not m:
                continue
            slug = m.group(1).lower()
            if any(d in slug for d in desen):
                tutulan.append(blok)
        if i % 10 == 0 or i == len(tr):
            print('  [%d/%d]  taranan %s  tutulan %d' % (i, len(tr), f'{taranan:,}', len(tutulan)))
        time.sleep(0.25)

    with io.open(CIKTI, 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset '
                'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n')
        f.write('\n'.join(tutulan))
        f.write('\n</urlset>\n')
    print('\n-> %s   %d adres  (%.1f MB)' % (
        CIKTI, len(tutulan), os.path.getsize(CIKTI) / 1048576))
    print('Simdi:  python analiz/2_foto.py')


if __name__ == '__main__':
    main()
