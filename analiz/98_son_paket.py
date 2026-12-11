# -*- coding: utf-8 -*-
"""Uygulamaya yüklenecek son kataloğu tek zip yapar: Masaüstü/glowestprodson.zip (29.10.2026).

    python analiz/98_son_paket.py        (60 -> 64 -> 82 -> 66 -> 66b -> 90 -> 91 sonrasında)
İçerik:
    fotograflar/<Marka>/<dosya>.jpg      uygulamadaki ürünler (5_Uygulama_Yukleme_Listesi 'Yüklenecek')
    yeni-urunler/<Marka>/<dosya>.jpg     uygulamada olmayan, bizim bulduğumuz ürünler (yeni-urunler/*/_liste.csv)
    Katalog.xlsx                         her fotoğraf için ürün kimliği, marka, ad, zip içi yol, kaynak
Çıkarılacak (6_Cikarilacaklar.csv) ve fotoğrafsız ürünler zipe girmez. Sonunda zip açılıp her satırın dosyası doğrulanır.
"""
import os, io, csv, glob, zipfile, re
import openpyxl
from openpyxl.styles import Font, PatternFill

K = r'C:/Users/Trimatic/Desktop/GlowGuide_Rapor'
Z = r'C:/Users/Trimatic/Desktop/glowestprodson.zip'
C = {r['kimlik'] for r in csv.DictReader(io.open(os.path.join(K, '6_Cikarilacaklar.csv'), encoding='utf-8-sig'))}
GUV = lambda s: re.sub(r'[\\/:*?"<>|]', '-', s).rstrip(' .')

S = []   # kimlik, grup, marka, ad, kaynak dosya, zip yolu, kaynak
ws = openpyxl.load_workbook(os.path.join(K, '5_Uygulama_Yukleme_Listesi.xlsx'), read_only=True)['Yüklenecek']
for r in list(ws.iter_rows(values_only=True))[1:]:
    if not r or not r[0] or r[0] in C: continue
    yol = r[3].split('/', 1)[1]                    # 'şeymaürünfotolar/<Marka>/<dosya>'
    S.append([r[0], 'Uygulamada var', r[1], r[2], 'guncel-fotograflar/' + yol, 'fotograflar/' + yol, r[4] or ''])
for p in sorted(glob.glob('yeni-urunler/*/_liste.csv')):
    m = os.path.basename(os.path.dirname(p))
    for r in csv.DictReader(io.open(p, encoding='utf-8-sig')):
        if r['Urun kimligi'] in C: continue
        S.append([r['Urun kimligi'], 'Uygulamada yok (yeni)', m, r['Uygulamadaki ad'], 'yeni-urunler/%s/%s' % (m, r['Dosya']),
                  'yeni-urunler/%s/%s' % (GUV(m), r['Dosya']), r['Fotograf kaynagi']])

eksik = [s for s in S if not os.path.exists(s[4])]
assert not eksik, eksik[:5]

wb = openpyxl.Workbook(); a = wb.active; a.title = 'Katalog'
a.append(['Ürün kimliği', 'Grup', 'Marka', 'Ürün adı', 'Fotoğraf (zip içi)', 'Fotoğraf kaynağı'])
for c in a[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='7A3E9D')
for s in sorted(S, key=lambda s: (s[1], s[2].lower(), s[3].lower())):
    a.append([s[0], s[1], s[2], s[3], s[5], s[6]])
for col, w in zip('ABCDEF', (24, 22, 18, 55, 70, 30)): a.column_dimensions[col].width = w
a.freeze_panes = 'A2'; a.auto_filter.ref = a.dimensions
xl = os.path.join(os.path.dirname(Z), '_katalog_tmp.xlsx'); wb.save(xl)

yazilan = set()
with zipfile.ZipFile(Z, 'w', zipfile.ZIP_DEFLATED) as z:
    for s in S:
        if s[5] in yazilan: continue                 # kopya kayıtlar aynı dosyayı paylaşır
        z.write(s[4], s[5]); yazilan.add(s[5])
    z.write(xl, 'Katalog.xlsx')
os.remove(xl)

with zipfile.ZipFile(Z) as z:                        # doğrulama
    ad = set(z.namelist()); bozuk = z.testzip()
yok = [s[5] for s in S if s[5] not in ad]
print('urun', len(S), '| uygulamada', sum(s[1] == 'Uygulamada var' for s in S), '| yeni', sum(s[1] != 'Uygulamada var' for s in S),
      '| foto dosyasi', len(yazilan), '| zipte eksik', len(yok), '| bozuk', bozuk, '| MB', round(os.path.getsize(Z) / 1e6, 1))
