# -*- coding: utf-8 -*-
"""Yeni (uygulamada olmayan) urunlerin fotograflarini teslim eder.

    python analiz/74_yeni_teslim.py "<Marka>"
Girdi : analiz/guncel/yeni_marka/<Marka>_liste.csv  (elle derlenen katalog; sutunlar asagida)
        no, ad, tur, raftaki_ad, kaynak, foto, kirp, urun_sayfasi, magazalar, durum, not
        foto : yerel dosya ya da adres;  kirp : "x0,y0,x1,y1" ya da "oto" (urun altindaki yaziyi atar) ya da "orta" (yandaki rozet/seridi atar) ya da "orta+oto", bos olabilir
        durum: "teslim" -> fotograf islenir; "bekle" -> fotograf yok / uygun degil (not'ta neden); "elendi" -> kapsam disi / kalkmis
Cikti : yeni-urunler/<Marka>/<ad>.jpg + _liste.csv (38_teslim.py), analiz/guncel/yeni_marka/<Marka>_secim.csv
Urun kimligi: YENI-<marka>-<no>; ad = markanin Turkiye'deki raf adi (marka adiyla baslar).
"""
import sys, os, io, csv, re, subprocess
from PIL import Image

marka = sys.argv[1]
sl = re.sub(r'[^a-z0-9]+', '-', marka.lower()).strip('-')
L = list(csv.DictReader(io.open('analiz/guncel/yeni_marka/%s_liste.csv' % marka, encoding='utf-8-sig')))
os.makedirs('analiz/guncel/yeni_marka/foto', exist_ok=True)
rows = []
for r in L:
    if r['durum'] != 'teslim':
        continue
    f = r['foto']
    k = r.get('kirp') or ''
    if 'orta' in k or 'oto' in k:   # 'orta': yandaki rozet/serit, 'oto': ust/alttaki yazi; 'orta+oto' ikisi birden
        im = Image.open(f).convert('RGB')
        for eksen in [e for e in ('orta', 'oto') if e in k]:
            g = im.convert('L').point(lambda v: 255 if v < 235 else 0)
            n = im.width if eksen == 'orta' else im.height
            dilim = (lambda i: (i, 0, i + 1, im.height)) if eksen == 'orta' else (lambda i: (0, i, im.width, i + 1))
            dolu = [i for i in range(n) if g.crop(dilim(i)).getbbox()]
            par, bas = [], dolu[0]
            for i0, i1 in zip(dolu, dolu[1:] + [10 ** 9]):
                if i1 - i0 > 12:
                    par.append((bas, i0))
                    bas = i1
            if eksen == 'orta':   # goruntu merkezine en yakin bolge
                a0, a1 = min(par, key=lambda p: abs((p[0] + p[1]) / 2 - n / 2))
                im = im.crop((max(0, a0 - 4), 0, min(n, a1 + 5), im.height))
            else:                 # en uzun bolge
                a0, a1 = max(par, key=lambda p: p[1] - p[0])
                im = im.crop((0, max(0, a0 - 4), im.width, min(n, a1 + 5)))
        f = 'analiz/guncel/yeni_marka/foto/%s_%s.png' % (sl, r['no'])
        im.save(f)
    elif r.get('kirp'):
        x0, y0, x1, y1 = [int(v) for v in r['kirp'].split(',')]
        im = Image.open(f).convert('RGB').crop((x0, y0, x1, y1))
        f = 'analiz/guncel/yeni_marka/foto/%s_%s.png' % (sl, r['no'])
        im.save(f)
    rows.append(['YENI-%s-%s' % (sl, r['no']), r['ad'], r['raftaki_ad'], r['kaynak'], f, r['urun_sayfasi'],
                 '%s | Satıldığı yerler: %s%s' % (r['tur'], r['magazalar'], (' | ' + r['not']) if r['not'] else '')])
yol = 'analiz/guncel/yeni_marka/%s_secim.csv' % marka
with io.open(yol, 'w', encoding='utf-8-sig', newline='') as fo:
    w = csv.writer(fo)
    w.writerow(['urun_id', 'uygulamadaki_ad', 'raftaki_ad', 'kaynak', 'foto', 'urun_sayfasi', 'not'])
    w.writerows(rows)
print('%s: katalog %d, teslim %d' % (marka, len(L), len(rows)))
subprocess.run([sys.executable, 'analiz/38_teslim.py', yol, 'yeni-urunler'], check=True)
