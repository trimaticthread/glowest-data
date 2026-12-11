# -*- coding: utf-8 -*-
"""Urun -> magaza kayitlari: her urun icin verilen desenlere uyan Watsons / Gratis /
Rossmann kayitlarini (adres + tum fotograflar) bulur. Gozle eslestirme icin.

Girdi CSV: urun_id, ad, desen   (desen: slug icinde aranacak duzenli ifade)
    python analiz/41_magaza_bul.py analiz/guncel/loreal_eslesme.csv

Cikti: ayni adla _bulunan.csv  (urun_id, ad, magaza, adres, fotograflar)
"""
import sys, os, io, re, csv, glob

KOK = 'kaynak/guncel_2026-10-19'


def bloklar(yol):
    t = io.open(yol, encoding='utf-8', errors='replace').read()
    for b in t.split('<url>')[1:]:
        loc = re.search(r'<loc>([^<]+)</loc>', b)
        if loc:
            yield loc.group(1).strip(), [i.strip() for i in re.findall(r'<image:loc>([^<]+)</image:loc>', b)]


def main():
    girdi = sys.argv[1]
    kayit = []
    for loc, imgs in bloklar(os.path.join(KOK, 'watsons_urunler.xml')):
        if '/p/' in loc:
            kayit.append(('Watsons', loc, loc.split('/')[3], imgs))
    for loc, imgs in bloklar(os.path.join(KOK, 'gratis_urunler.xml')):
        if '-p-' in loc:
            kayit.append(('Gratis', loc, loc.rstrip('/').split('/')[-1], imgs))
    for y in sorted(glob.glob(os.path.join(KOK, 'rossmann_urunler_*.xml'))):
        for loc, imgs in bloklar(y):
            if '-p-' in loc:
                kayit.append(('Rossmann', loc, loc.rstrip('/').split('/')[-1], imgs))
    satirlar = list(csv.DictReader(io.open(girdi, encoding='utf-8-sig')))
    cikti = os.path.splitext(girdi)[0] + '_bulunan.csv'
    with io.open(cikti, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['urun_id', 'ad', 'magaza', 'adres', 'fotograf_sayisi', 'fotograflar'])
        for s in satirlar:
            d = re.compile(s['desen'], re.I)
            bul = [k for k in kayit if d.search(k[2])]
            print('%-62s %s' % (s['ad'][:62], ' '.join('%s:%d' % (m[0][0], len(m[3])) for m in bul) or 'YOK'))
            for m, loc, slug, imgs in bul:
                w.writerow([s['urun_id'], s['ad'], m, loc, len(imgs), ' '.join(imgs)])
    print('->', cikti)


if __name__ == '__main__':
    main()
