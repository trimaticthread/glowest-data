# -*- coding: utf-8 -*-
"""Tek ana tablo: uygulamadaki her ürün + bizim bulduğumuz (uygulamada olmayan) her ürün, ürün başına bir satır (27.10.2026).

    python analiz/91_ana_veri.py        (66 + 66b + 90'dan sonra, 67'den önce; 67 bu dosyayı teslim klasörüne/zip'e koyar)
Girdi : GlowGuide_Rapor/1_GlowGuide_Fotograf_Raporu.xlsx 'Tüm Ürünler' (uygulama ürünleri ve durumları),
        yeni-urunler/*/_liste.csv (bulduğumuz, fotoğrafı hazır), GlowGuide_Rapor/4_olmayan_urunler/Olmayan_Urunler.xlsx
Çıktı : GlowGuide_Rapor/0_Ana_Veri.xlsx — 'Özet' (sayılar + tutarlılık denetimi) ve 'Ana Veri' (tek tablo, filtreli)
Denetim: hazır her ürünün fotoğraf dosyası teslim klasöründe var mı, klasörde listede olmayan fotoğraf var mı, kimlik tekrarı var mı.
"""
import os, io, re, csv, glob
from collections import Counter
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill

K = r'C:/Users/Trimatic/Desktop/GlowGuide_Rapor'
YOL = lambda z: z.replace('YENİ ÜRÜNLER/', 'yeni-urunler/', 1) if z.startswith('YENİ ÜRÜNLER/') else 'guncel-fotograflar/' + z
GUV = lambda s: re.sub(r'[\\/:*?"<>|]', '-', s).rstrip(' .')    # Windows klasör adı sonda nokta alamaz (Cream Co. -> Cream Co)

ISLEM = {
    'Fotoğraf hazır': 'Yeni fotoğrafı yükle',
    'Kapsam dışı': 'Uygulamadan çıkarılabilir (Şeyma kuralı)',
    'Üretimden kalktı': 'Uygulamadan çıkarılması önerilir',
    "Türkiye'de satılmıyor": 'Uygulamadan çıkarılması önerilir',
    'Kopya kayıt': 'Asıl kayıtla birleştir',
    'Onayınızı bekliyor': 'Karar bekliyor',
    'Adı değişti': 'Karar bekliyor (yeni adıyla aranacak)',
    'Doğrulanmadı': 'Karar bekliyor',
    'Uygun fotoğraf yok': 'Fotoğraf aranıyor',
}

S = []   # Kimlik, Grup, Marka, Ürün adı, Raftaki adı, Kategori, Hazır mı, Durum, Neden, Fotoğraf (zip içi), Kaynak, Ne yapılacak
ws = openpyxl.load_workbook(os.path.join(K, '1_GlowGuide_Fotograf_Raporu.xlsx'), read_only=True)['Tüm Ürünler']
bas = None
for r in ws.iter_rows(values_only=True):
    if bas is None:
        if r and r[0] == 'No': bas = list(r)
        continue
    if not (r and r[0] is not None and str(r[0]).isdigit()): continue
    d = dict(zip(bas, r)); hazir = d['Durum'] == 'Fotoğraf hazır' and d.get('Fotoğraf dosyası')
    foto = ''
    if hazir:
        m, f = d['Fotoğraf dosyası'].split('/', 1); foto = '%s/%s' % (GUV(m), f)
    S.append([d['Ürün kimliği'], 'Uygulamada var', d['Marka'], d['Ürün adı'], d.get('Raftaki adı') or '', d.get('Kategori') or '',
              'Hazır' if hazir else 'Hazır değil', d['Durum'], '' if hazir else (d.get('Neden (ayrıntı)') or ''),
              foto, d.get('Fotoğraf kaynağı') or '' if hazir else '', ISLEM.get(d['Durum'], 'Karar bekliyor')])
for p in sorted(glob.glob('yeni-urunler/*/_liste.csv')):
    m = os.path.basename(os.path.dirname(p))
    for r in csv.DictReader(io.open(p, encoding='utf-8-sig')):
        S.append([r['Urun kimligi'], 'Uygulamada yok (bizim bulduğumuz)', m, r['Uygulamadaki ad'], r['Raftaki adi (Turkiye)'],
                  (r.get('Not') or '').split(' | ')[0], 'Hazır', 'Fotoğraf hazır', '', 'YENİ ÜRÜNLER/%s/%s' % (m, r['Dosya']),
                  r['Fotograf kaynagi'], 'Uygulamaya eklenebilir (Şeyma kararı)'])
ol = openpyxl.load_workbook(os.path.join(K, '4_olmayan_urunler', 'Olmayan_Urunler.xlsx'), read_only=True).active
for r in list(ol.iter_rows(values_only=True))[3:]:
    if r and r[0] is not None:
        S.append(['', 'Uygulamada yok (bizim bulduğumuz)', r[1], r[2], '', r[3] or '', 'Hazır değil', 'Uygun fotoğraf yok', r[4] or '',
                  '', r[5] or '', 'Şeyma karar verecek (4_olmayan_urunler klasörü)'])

# --- tutarlılık denetimi ---
hz = [s for s in S if s[6] == 'Hazır']
eksik = [s[9] for s in hz if not os.path.exists(YOL(s[9]))]          # zip içi yol -> projedeki ana klasör
kullanilan = {YOL(s[9]) for s in hz}
klasor = {f.replace('\\', '/') for f in glob.glob('guncel-fotograflar/*/*.jpg') + glob.glob('yeni-urunler/*/*.jpg')}
artik = sorted(klasor - kullanilan)
tekrar = [k for k, v in Counter(s[0] for s in S if s[0]).items() if v > 1]

wb = openpyxl.Workbook(); o = wb.active; o.title = 'Özet'
H = PatternFill('solid', fgColor='7A3E9D'); HW = Font(bold=True, color='FFFFFF'); B = Font(bold=True)
o.append(['GlowGuide — ana veri (tek tablo)']); o['A1'].font = Font(bold=True, size=14)
o.append(['Her ürün bir satır. "Ana Veri" sayfasında filtreyle bakılır. Fotoğraf sütunu, teslim klasörü / zip içindeki dosya yolu.'])
o.append([])
o.append(['', 'Hazır', 'Hazır değil', 'Toplam'])
for c in o[4]: c.font = HW; c.fill = H
for g in ('Uygulamada var', 'Uygulamada yok (bizim bulduğumuz)'):
    gs = [s for s in S if s[1] == g]
    o.append([g, sum(s[6] == 'Hazır' for s in gs), sum(s[6] != 'Hazır' for s in gs), len(gs)])
o.append(['TOPLAM', len(hz), len(S) - len(hz), len(S)])
for c in o[o.max_row]: c.font = B
o.append([]); o.append(['Hazır değil — nedenleri', 'Ürün', 'Ne yapılacak'])
for c in o[o.max_row]: c.font = HW; c.fill = H
for dur, n in Counter(s[7] for s in S if s[6] != 'Hazır').most_common():
    o.append([dur, n, ISLEM.get(dur, '')])
o.append([]); o.append(['Tutarlılık denetimi', 'Sonuç'])
for c in o[o.max_row]: c.font = HW; c.fill = H
o.append(['Hazır ürünün fotoğrafı teslim klasöründe yok', len(eksik)])
o.append(['Teslim klasöründe tabloda olmayan fotoğraf', len(artik)])
o.append(['Aynı kimlik birden çok satırda', len(tekrar)])
o.append(['Hazır ürün sayısı = teslim klasöründeki fotoğraf', '%d ürün / %d dosya (kopya kayıtlar aynı dosyayı paylaşır)' % (len(hz), len(klasor))])
o.column_dimensions['A'].width = 48; o.column_dimensions['B'].width = 14; o.column_dimensions['C'].width = 46; o.column_dimensions['D'].width = 10

a = wb.create_sheet('Ana Veri')
a.append(['Ürün kimliği', 'Grup', 'Marka', 'Ürün adı', 'Raftaki adı (Türkiye)', 'Kategori', 'Hazır mı', 'Durum', 'Neden (hazır değilse)',
          'Fotoğraf (zip içindeki yol)', 'Fotoğraf kaynağı', 'Ne yapılacak'])
for c in a[1]: c.font = HW; c.fill = H; c.alignment = Alignment(wrap_text=True, vertical='center')
YES, NO = PatternFill('solid', fgColor='E2EFDA'), PatternFill('solid', fgColor='FCE4D6')
for s in sorted(S, key=lambda s: (s[1] != 'Uygulamada var', s[6] != 'Hazır', s[2].lower(), s[3].lower())):
    a.append(s); a.cell(a.max_row, 7).fill = YES if s[6] == 'Hazır' else NO
for c, w in zip('ABCDEFGHIJKL', (22, 22, 18, 46, 40, 14, 11, 22, 50, 60, 22, 36)):
    a.column_dimensions[c].width = w
a.freeze_panes = 'A2'; a.auto_filter.ref = a.dimensions
wb.save(os.path.join(K, '0_Ana_Veri.xlsx'))
print('satir', len(S), '| hazir', len(hz), '| hazir degil', len(S) - len(hz), '| eksik foto', len(eksik), eksik[:3],
      '| artik foto', len(artik), artik[:5], '| tekrar id', len(tekrar))
