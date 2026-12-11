# -*- coding: utf-8 -*-
"""Fotoğrafı formata uymadığı için bekleyen yeni ürünleri Şeyma'nın kararına ayrı klasörde sunar (26.10.2026).

    python analiz/81_olmayan_urunler.py
Çıktı: GlowGuide_Rapor/4_olmayan_urunler/ (marka klasörleri: "<ürün> - 1 kaynak.jpg", varsa "<ürün> - 2 yapay zeka denemesi.jpg"),
       Olmayan_Urunler.xlsx (ürün, marka, neden, kaynak mağaza, dosyalar), _kontrol_sayfasi.jpg.
Kaynak görseller analiz/guncel/olmayan/ altında kalıcı kopya olarak tutulur (scratchpad'e bağlı kalmasın diye).
"""
import os, io, csv, glob, shutil, zipfile
from PIL import Image, ImageDraw, ImageFont
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YM = os.path.join(KOK, 'analiz', 'guncel', 'yeni_marka')
SAK = os.path.join(KOK, 'analiz', 'guncel', 'olmayan')
CIK = os.path.join(os.path.dirname(KOK), 'GlowGuide_Rapor', '4_olmayan_urunler')
RD = os.path.join(KOK, 'analiz', 'guncel', 'rembg_deneme')
# anahtar -> (kaynak görsel(ler)i [analiz/guncel/olmayan altındaki adı], yapay zekâ denemesi (rembg_deneme altında) | None, kaynak mağaza)
G = {
 'Cla06': (['Cla06_0.png'], None, 'clasycare.com'),
 'Cla08': (['Cla08_0.png'], None, 'clasycare.com'),
 'Cla12': (['Cla12_0.png'], None, 'clasycare.com'),
 'Cre07': (['Cre07_0.img'], 'toplu/Cre07.png', 'Dermoeczanem'),
 'Niv18': (['Niv18_4.img'], 'toplu/Niv18.png', 'Gratis'),
 'Niv19': (['Niv21_0.jpg'], 'toplu/Niv19.png', 'Rossmann'),
 'Niv32': (['Niv32_0.jpg', 'Niv32_2.jpg'], None, 'Rossmann'),
 'Niv34': (['Niv34_2.jpg'], None, 'Dermoeczanem'),
 'Niv36': (['Niv36_2.jpg'], 'toplu2/Niv36.png', 'Rossmann'),
 'Niv37': (['Niv37_2.jpg'], None, 'Rossmann'),
 'Niv38': (['Niv38_0.jpg'], None, 'Gratis'),
 'Niv39': ([], None, '—'),
 'Niv40': (['Niv40_0.jpg'], None, 'Gratis'),
 'Sin20': (['Sin20_0.jpg'], None, 'Gratis'),
 'Ski26': (['Ski26_0.jpg'], None, 'Trendyol'),
 'Ski28': (['Ski28_1.jpg'], 'toplu2/Ski28.png', 'Trendyol'),
 'The09': (['The09_0.jpg'], None, 'Gratis'),
 'The19': (['The19_0.jpg'], None, 'Gratis'),
}
ON = {'Cla': 'Clasy Care', 'Cre': 'Cream Co.', 'Niv': 'Nivea', 'Sin': 'Sinoz', 'Ski': 'Skin401', 'The': 'The Ceel'}


def guvenli(s):
    return ''.join('-' if c in '\\/:*?"<>|' else c for c in s).strip()


def beyaz(f):
    im = Image.open(f).convert('RGBA'); z = Image.new('RGBA', im.size, (255, 255, 255, 255)); z.alpha_composite(im)
    return z.convert('RGB')


bekle = {}
for p in glob.glob(os.path.join(YM, '*_liste.csv')):
    m = os.path.basename(p)[:-10]
    for x in csv.DictReader(io.open(p, encoding='utf-8-sig')):
        if x['durum'] == 'bekle':
            bekle[m[:3] + x['no']] = (m, x)
shutil.rmtree(CIK, ignore_errors=True); os.makedirs(CIK)
satir, kontak = [], []
for k in sorted(bekle):
    m, x = bekle[k]
    kay, ai, mg = G.get(k, ([], None, ''))
    os.makedirs(os.path.join(CIK, m), exist_ok=True)
    dosyalar = []
    for i, f in enumerate(kay):
        hedef = '%s - %d kaynak.jpg' % (guvenli(x['ad']), i + 1)
        beyaz(os.path.join(SAK, f)).save(os.path.join(CIK, m, hedef), quality=92)
        dosyalar.append(hedef); kontak.append((x['ad'], 'kaynak', os.path.join(CIK, m, hedef)))
    if ai:
        hedef = '%s - %d yapay zeka denemesi.jpg' % (guvenli(x['ad']), len(kay) + 1)
        beyaz(os.path.join(RD, ai)).save(os.path.join(CIK, m, hedef), quality=92)
        dosyalar.append(hedef); kontak.append((x['ad'], 'yapay zekâ denemesi', os.path.join(CIK, m, hedef)))
    satir.append([m, x['ad'], x['tur'], x['not'], mg, ', '.join(dosyalar) or 'Görsel yok'])
# Excel
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Olmayan Ürünler'
ws.append(['Fotoğrafı formata uymayan ürünler — Şeyma\'nın kararına (%d ürün)' % len(satir)])
ws['A1'].font = Font(bold=True, size=14)
ws.append(['Bu ürünler Türkiye\'de satılıyor ama bulunan bütün fotoğraflar kutulu, süslü ya da reklam görseli; yapay zekâyla temizleme '
           'de tutmadı. Klasörde her ürünün en iyi kaynak görseli (ve varsa yapay zekâ denemesi) var. Uygun gördükleriniz teslime alınabilir.'])
ws.merge_cells('A2:G2'); ws['A2'].alignment = Alignment(wrap_text=True); ws.row_dimensions[2].height = 45
bas = ['No', 'Marka', 'Ürün', 'Tür', 'Neden formata uymuyor', 'Kaynak mağaza', 'Klasördeki dosyalar', 'Karar (Şeyma)']
ws.append(bas)
for c in ws[3]:
    c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='7A3E9D'); c.alignment = Alignment(wrap_text=True, vertical='center')
for n, r in enumerate(satir, 1):
    ws.append([n] + r + [''])
    for c in ws[ws.max_row]:
        c.alignment = Alignment(wrap_text=True, vertical='top')
for col, w in zip('ABCDEFGH', (5, 13, 42, 13, 60, 16, 48, 18)):
    ws.column_dimensions[col].width = w
ws.freeze_panes = 'A4'
wb.save(os.path.join(CIK, 'Olmayan_Urunler.xlsx'))
# kontrol sayfası
F = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 13); FB = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 13)
C = 260
sh = Image.new('RGB', (5 * (C + 8), ((len(kontak) + 4) // 5) * (C + 40)), (225, 225, 225)); d = ImageDraw.Draw(sh)
for n, (ad, tur, f) in enumerate(kontak):
    im = Image.open(f); im.thumbnail((C, C)); X, Y = (n % 5) * (C + 8), (n // 5) * (C + 40)
    sh.paste(Image.new('RGB', (C, C), 'white'), (X, Y)); sh.paste(im, (X + (C - im.width) // 2, Y + (C - im.height) // 2))
    d.text((X + 2, Y + C + 3), ad[:38], font=FB, fill=(20, 20, 20)); d.text((X + 2, Y + C + 20), tur, font=F, fill=(120, 40, 140))
sh.save(os.path.join(CIK, '_kontrol_sayfasi.jpg'), quality=90)
# zip
print(len(satir), 'urun', len(kontak), 'gorsel')   # zip yalniz gonderirken kurulur
