# -*- coding: utf-8 -*-
"""Bir markanin Turkiye magazalarindaki GUNCEL listesini cikarir.

Kaynaklar (kaynak/guncel_2026-10-19): Watsons, Gratis, Rossmann site haritalari
ve kaynak/ altindaki eczane site haritalari (Eylul 2026).

    python analiz/40_marka_kaynak.py ozet              markalarin magaza kapsami
    python analiz/40_marka_kaynak.py "L'Oréal Paris"   marka listesi (ekrana + CSV)
"""
import sys, os, re, io, csv, json, glob, unicodedata

KOK = 'kaynak/guncel_2026-10-19'


def sade(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def bloklar(yol):
    t = io.open(yol, encoding='utf-8', errors='replace').read()
    for b in t.split('<url>')[1:]:
        loc = re.search(r'<loc>([^<]+)</loc>', b)
        if not loc:
            continue
        imgs = re.findall(r'<image:loc>([^<]+)</image:loc>', b)
        bas = re.search(r'<image:title>([^<]+)</image:title>', b)
        yield loc.group(1).strip(), [i.strip() for i in imgs], (bas.group(1) if bas else '')


def magazalar():
    out = []
    for loc, imgs, _ in bloklar(os.path.join(KOK, 'watsons_urunler.xml')):
        if '/p/' in loc:
            out.append(('Watsons', loc, loc.split('/')[3], imgs))
    for loc, imgs, _ in bloklar(os.path.join(KOK, 'gratis_urunler.xml')):
        if '-p-' in loc:
            out.append(('Gratis', loc, loc.rstrip('/').split('/')[-1], imgs))
    for y in sorted(glob.glob(os.path.join(KOK, 'rossmann_urunler_*.xml'))):
        for loc, imgs, _ in bloklar(y):
            if '-p-' in loc:
                out.append(('Rossmann', loc, loc.rstrip('/').split('/')[-1], imgs))
    for ad in ('dermoeczanem', 'dermokozmetika', 'sevil', 'narecza', 'cosmetica', 'dermomarket', 'dermolist'):
        y = os.path.join('kaynak', ad + '.xml')
        if os.path.exists(y):
            for loc, imgs, bas in bloklar(y):
                out.append((ad, loc, sade(bas) or loc.rstrip('/').split('/')[-1], imgs))
    return out


def marka_deseni(marka):
    s = sade(marka)
    ozel = {'l-oreal-paris': r"(^|-)l-?oreal", 'la-roche-posay': r'la-roche', 'maru-derm': r'maru-?derm',
            'dr-ceuracle': r'ceuracle', 'i-m-from': r'(^|-)i-?m-from', 'ma-nyo': r'(^|-)ma-?nyo',
            'cream-co': r'cream-co', 'avene': r'(^|-)avene', 'estee-lauder': r'estee-lauder',
            'the-purest-solutions': r'purest-solution', 'janssen-cosmetics': r'janssen',
            'dr-althea': r'althea', 'by-wishtrend': r'wishtrend', 'she-vec': r'she-?vec',
            'beauty-of-joseon': r'joseon', 'holika-holika': r'holika', 'vt-cosmetics': r'(^|-)vt-cosmetics'}
    return re.compile(ozel.get(s, r'(^|-)' + re.escape(s) + r'(-|$)'))


def katalog():
    v = json.load(open('analiz/veri.json', encoding='utf-8'))
    return v['urunler']


def main():
    hedef = sys.argv[1]
    mg = magazalar()
    urunler = katalog()
    if hedef == 'ozet':
        from collections import Counter, defaultdict
        sayim = Counter(u['m'] for u in urunler)
        print('%-22s %5s   %s' % ('MARKA', 'URUN', 'Watsons Gratis Rossmann eczane'))
        for marka, n in sayim.most_common():
            d = marka_deseni(marka)
            k = defaultdict(int)
            for magaza, loc, slug, imgs in mg:
                if d.search(slug):
                    k['eczane' if magaza not in ('Watsons', 'Gratis', 'Rossmann') else magaza] += 1
            print('%-22s %5d   %7d %6d %8d %6d' % (marka[:22], n, k['Watsons'], k['Gratis'], k['Rossmann'], k['eczane']))
        return
    d = marka_deseni(hedef)
    satir = [(m, loc, slug, imgs) for m, loc, slug, imgs in mg if d.search(slug)]
    os.makedirs('analiz/guncel', exist_ok=True)
    yol = 'analiz/guncel/%s_magaza_listesi.csv' % sade(hedef)
    with io.open(yol, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['magaza', 'urun_adresi', 'slug', 'fotograf_sayisi', 'ilk_fotograf'])
        for m, loc, slug, imgs in sorted(satir, key=lambda x: (x[2], x[0])):
            w.writerow([m, loc, slug, len(imgs), imgs[0] if imgs else ''])
    print('magaza kaydi: %d  -> %s' % (len(satir), yol))


if __name__ == '__main__':
    main()
