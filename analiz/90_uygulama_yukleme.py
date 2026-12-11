# -*- coding: utf-8 -*-
"""Uygulamadaki eski fotoğrafların hepsi kaldırılıp yerine bizim setimiz konacağı için yükleme listesi (27.10.2026).

    python analiz/90_uygulama_yukleme.py        (66 + 66b'den sonra; 67 bu dosyayı teslim klasörüne/zip'e de koyar)
Girdi : GlowGuide_Rapor/1_GlowGuide_Fotograf_Raporu.xlsx 'Tüm Ürünler' sayfası (uygulamadaki her ürün, durum, fotoğraf dosyası)
Çıktı : GlowGuide_Rapor/5_Uygulama_Yukleme_Listesi.xlsx
        Sayfa 1 'Özet'          : kaç ürüne yeni fotoğraf, kaç ürün fotoğrafsız kalacak (nedenine göre)
        Sayfa 2 'Yüklenecek'    : Ürün kimliği -> zip içindeki fotoğraf yolu (yüklemeyi yapan kişi için)
        Sayfa 3 'Fotoğrafsız'   : fotoğrafsız kalacak ürünler ve önerilen işlem
"""
import os, re
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill

K = r'C:/Users/Trimatic/Desktop/GlowGuide_Rapor'
wb = openpyxl.load_workbook(os.path.join(K, '1_GlowGuide_Fotograf_Raporu.xlsx'), read_only=True)
ws = wb['Tüm Ürünler']
bas, satir = None, []
for r in ws.iter_rows(values_only=True):
    if bas is None:
        if r and r[0] == 'No':
            bas = list(r)
        continue
    if r and r[0] is not None and str(r[0]).isdigit():
        satir.append(dict(zip(bas, r)))
print('uygulama urun', len(satir))

# 29.10: kullanıcı kuralıyla çıkarılacak kayıtlar (kopya / TR'de yok / üretimden kalktı / misel su, kağıt maske, eyeliner)
import csv, io
CIK = {r['kimlik']: r for r in csv.DictReader(io.open(os.path.join(K, '6_Cikarilacaklar.csv'), encoding='utf-8-sig'))}
GRUP = {'kopya': 'Kopya kayıt (asıl kayıtla birleşir)', 'uretimden_kalkti': 'Üretimden kalktı', 'trde_satilmiyor': "Türkiye'de satılmıyor",
        'kapsam_disi': 'Kapsam dışı (misel su / kağıt maske / eyeliner)'}

ISLEM = {
    'Kapsam dışı': ('Uygulamadan çıkarılabilir', "Şeyma kuralı (misel su / kağıt maske / eyeliner); fotoğrafı kasıtlı olarak yok"),
    'Üretimden kalktı': ('Uygulamadan çıkarılması önerilir', 'Ürün artık üretilmiyor / satışta değil'),
    "Türkiye'de satılmıyor": ('Uygulamadan çıkarılması önerilir', "Türkiye'de hiçbir mağazada bulunamadı"),
    'Kopya kayıt': ('Asıl kayıtla birleştirilmeli', 'Aynı ürünün ikinci kaydı; asıl kayda fotoğraf yüklenir'),
    'Onayınızı bekliyor': ('Karar bekliyor', 'Hangi ürün / ton olduğu belirsiz; karar verilince fotoğraf bulunur'),
    'Adı değişti': ('Karar bekliyor', 'Ürünün adı / ambalajı değişmiş; yeni adıyla fotoğraf aranacak'),
    'Doğrulanmadı': ('Karar bekliyor', 'Satışta olup olmadığı doğrulanamadı'),
    'Uygun fotoğraf yok': ('Fotoğraf aranıyor', 'Satışta ama kurala uyan fotoğrafı henüz bulunamadı'),
}
yuk, yok, cik = [], [], []
for d in satir:
    c = CIK.get(d['Ürün kimliği'])
    if c:
        cik.append([d['Ürün kimliği'], d['Marka'], d['Ürün adı'], GRUP.get(c['grup'], c['grup']), c['dayanak'], c.get('asil_kimlik') or ''])
    elif d['Durum'] == 'Fotoğraf hazır' and d.get('Fotoğraf dosyası'):
        m, f = d['Fotoğraf dosyası'].split('/', 1)
        m = re.sub(r'[\/:*?"<>|]', '-', m).rstrip(' .')     # klasör adı Windows'ta ':' ve sonda nokta alamaz (Ma:nyo -> Ma-nyo, Cream Co. -> Cream Co)
        yuk.append([d['Ürün kimliği'], d['Marka'], d['Ürün adı'], 'şeymaürünfotolar/%s/%s' % (m, f), d.get('Fotoğraf kaynağı') or ''])
    else:
        i, n = ISLEM.get(d['Durum'], ('Karar bekliyor', d.get('Neden (ayrıntı)') or ''))
        yok.append([d['Ürün kimliği'], d['Marka'], d['Ürün adı'], d['Durum'], i, n])

out = openpyxl.Workbook()
B = Font(bold=True); H = PatternFill('solid', fgColor='7A3E9D'); HW = Font(bold=True, color='FFFFFF')


def baslik(s, row):
    s.append(row)
    for c in s[s.max_row]:
        c.font = HW; c.fill = H; c.alignment = Alignment(wrap_text=True, vertical='center')


o = out.active; o.title = 'Özet'
o.append(['Uygulama fotoğraf değişimi — yükleme listesi']); o['A1'].font = Font(bold=True, size=14)
o.append(['Uygulamadaki eski fotoğrafların hepsi kaldırılıp yerine bu set konacak. Aşağıdaki ürünler yeni fotoğraf alır; '
          'kalanlar fotoğrafsız kalır (nedenleri ve önerilen işlem "Fotoğrafsız" sayfasında).'])
o.merge_cells('A2:C2'); o['A2'].alignment = Alignment(wrap_text=True); o.row_dimensions[2].height = 45
o.append([])
baslik(o, ['', 'Ürün sayısı', 'Ne olacak'])
o.append(['Yeni fotoğrafı yüklenecek', len(yuk), '"Yüklenecek" sayfası: ürün kimliği -> zip içindeki dosya'])
o.append(['Fotoğrafsız kalacak', len(yok), '"Fotoğrafsız" sayfası'])
from collections import Counter
for (dur, n) in sorted(Counter(y[3] for y in yok).items(), key=lambda x: -x[1]):
    o.append(['   ' + dur, n, ISLEM.get(dur, ('', ''))[0]])
r_cik = o.max_row + 1
o.append(['Uygulamadan çıkarılacak', len(cik), '"Çıkarılacak" sayfası: bu kayıtlar silinir (kopyalar asıl kayda birleşir)'])
for (g, n) in sorted(Counter(c_[3] for c_ in cik).items(), key=lambda x: -x[1]):
    o.append(['   ' + g, n, ''])
o.append(['Toplam (uygulamadaki ürün)', len(satir), ''])
for r in (5, 6, r_cik, o.max_row):
    o.cell(r, 1).font = B; o.cell(r, 2).font = B
o.column_dimensions['A'].width = 34; o.column_dimensions['B'].width = 13; o.column_dimensions['C'].width = 62

y = out.create_sheet('Yüklenecek')
baslik(y, ['Ürün kimliği', 'Marka', 'Ürün adı (uygulamadaki)', 'Fotoğraf (zip içindeki yol)', 'Fotoğraf kaynağı'])
for r in sorted(yuk, key=lambda r: (r[1], r[2])):
    y.append(r)
for c, w in zip('ABCDE', (24, 18, 50, 70, 28)):
    y.column_dimensions[c].width = w
y.freeze_panes = 'A2'; y.auto_filter.ref = y.dimensions

f = out.create_sheet('Fotoğrafsız')
baslik(f, ['Ürün kimliği', 'Marka', 'Ürün adı (uygulamadaki)', 'Durum', 'Önerilen işlem', 'Neden'])
for r in sorted(yok, key=lambda r: (r[4], r[3], r[1], r[2])):
    f.append(r)
for c, w in zip('ABCDEF', (24, 18, 50, 22, 32, 70)):
    f.column_dimensions[c].width = w
f.freeze_panes = 'A2'; f.auto_filter.ref = f.dimensions

x = out.create_sheet('Çıkarılacak')
baslik(x, ['Ürün kimliği', 'Marka', 'Ürün adı (uygulamadaki)', 'Neden', 'Dayanak', 'Birleşeceği asıl kayıt'])
for r in sorted(cik, key=lambda r: (r[3], r[1], r[2])):
    x.append(r)
for c, w in zip('ABCDEF', (24, 18, 50, 34, 70, 24)):
    x.column_dimensions[c].width = w
x.freeze_panes = 'A2'; x.auto_filter.ref = x.dimensions
out.save(os.path.join(K, '5_Uygulama_Yukleme_Listesi.xlsx'))
print('yuklenecek', len(yuk), '| fotografsiz', len(yok), Counter(y_[3] for y_ in yok), '| cikarilacak', len(cik))
