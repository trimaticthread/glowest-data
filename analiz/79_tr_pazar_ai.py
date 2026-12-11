# -*- coding: utf-8 -*-
"""78'in "yok" dedigi urunler icin Google AI Modu (26.10.2026, Brave) + magaza listesi dogrulamasi.

    python analiz/79_tr_pazar_ai.py      -> analiz/guncel/_tr_pazar_ai.csv (urun_id, sonuc, not); 66 raporu okur
sonuc: var | adi_degisti | yurt_disi | kalkti | dogrulanamadi
Kural: AI'nin "satista" demesi tek basina yetmez; Turkiye magazasi (resmi site, Gratis, Watsons, Rossmann, eczane, Korendy,
Trendyol) listesinde gorulmeyen urun "dogrulanamadi" yazilir.
"""
import io, csv, re

KARAR = [  # (urun adinda gecen ifade, sonuc, not)
    ('All About Clean 2-in-1', 'var', 'Clinique Türkiye sitesinde: All About Clean Temizleyici Jel + Peeling'),
    ('All About Eyes Brightening', 'var', 'Clinique Türkiye sitesinde: All About Eyes Göz Çevresini Aydınlatmaya Yardımcı Göz Serumu'),
    ('Self-heating Blackhead', 'var', 'Clinique Türkiye sitesinde: Isı Teknolojili Siyah Nokta Temizleyici'),
    ('Dark Spot Clearing Serum', 'adi_degisti', 'Yeni adı Even Better Clinical Radical Koyu Leke Serumu (Clinique Türkiye sitesinde)'),
    ('Deep Comfort Body Moisture', 'kalkti', 'Google AI Modu: üretimden kalktı'),
    ('Deep Comfort Body Wash', 'kalkti', 'Google AI Modu: üretimden kalktı; Clinique Türkiye sitesinde yok'),
    ('Dramatically Different Hydrating Jelly', 'var', 'Clinique Türkiye sitesinde'),
    ('Even Better Brightening Essence Lotion', 'yurt_disi', 'Google AI Modu: yalnız yurt dışında; Clinique Türkiye sitesinde yok'),
    ('Broad Spectrum Spf 21', 'kalkti', 'Google AI Modu: üretimden kalktı (yerine For Men Super Energizer)'),
    ('Charcoal Face Wash', 'var', 'Google AI Modu: Clinique TR, Boyner, Trendyol'),
    ('Happy Body Cream', 'yurt_disi', 'Google AI Modu: Türkiye mağazalarında yok, yalnız duty free'),
    ('Moisture Surge Lip', 'adi_degisti', 'Yeni adı Moisture Surge Lip Hydro-Plump Treatment / Nemlendirici Dudak Balmı'),
    ('Redness Solutions Daily Protective Base', 'yurt_disi', 'Google AI Modu: Türkiye\'de resmi satışı yok'),
    ('Repairwear Uplifting Firming Cream', 'kalkti', 'Google AI Modu: yerini Smart Clinical Repair serisi aldı'),
    ('Take The Day Off Cleansing Oil', 'var', 'Clinique Türkiye sitesinde: Take The Day Off Temizleme Yağı'),
    ('City Block Purifying Charcoal Clay Mask', 'adi_degisti', 'Yeni adı All About Clean Kömür Maskesi ve Peeling (Clinique Türkiye sitesinde)'),
    ('For Men Exfoliating Tonic', 'var', 'Google AI Modu: Clinique TR, Boyner, Trendyol'),
    ('For Men Oil Control Exfoliating Tonic', 'var', 'Google AI Modu: Clinique TR, Boyner, Hepsiburada'),
    ('For Men Oil Control Mattifying Moisturizer', 'var', 'Clinique Türkiye sitesinde: Yağ İçermeyen Yağlanma Karşıtı Nemlendirici'),
    ('For Men Post-Shave Soother', 'var', 'Clinique Türkiye sitesinde: Tıraş Sonrası Yatıştırıcı Losyon'),
    ('Pep-Start Daily Uv Protector', 'dogrulanamadi', 'Clinique Türkiye site haritasında var; Google AI Modu üretimden kalktı diyor'),
    ('Aloe Soothing Gel Moist', 'var', 'Eczane sitelerinde satışta'),
    ('Hyper Vitamin C 23', 'var', 'Eczane sitelerinde ve Gratis\'te satışta'),
    ('Mugwort Calming Cream', 'yurt_disi', 'Google AI Modu: yalnız yurt dışında; Türkiye mağazalarında yok'),
    ('Onion Newpair Sunscreen', 'adi_degisti', 'Yeni adı Onion Newpair Purple Tone Up Sun Cream (Gratis, Trendyol)'),
    ('Spot Saver Mugwort Powder Wash', 'yurt_disi', 'Google AI Modu: yalnız yurt dışında'),
    ('Yam Root Vegan Milk Cream', 'adi_degisti', 'Yeni adı Yam Root Vegan Barrier Cream (eczane sitelerinde)'),
    ('Hyper Acid4', 'var', 'Eczane sitelerinde satışta (AI Modu yurt dışı dedi; mağaza listesi esas alındı)'),
    ('Hyper Niacinamide 20', 'var', 'Eczane sitelerinde satışta (AI Modu yurt dışı dedi; mağaza listesi esas alındı)'),
    ('Hyper Retinol Ex', 'var', 'Eczane sitelerinde satışta (AI Modu yurt dışı dedi; mağaza listesi esas alındı)'),
    ('Mugwort Calming Deep Cleansing Balm', 'yurt_disi', 'Google AI Modu: yalnız yurt dışında'),
    ('Mugwort Calming Deep Cleansing Oil', 'yurt_disi', 'Google AI Modu: yalnız yurt dışında'),
    ('Onion Fresh Fluid Sun Cream', 'yurt_disi', 'Google AI Modu: yalnız yurt dışında'),
    ('Onion Fresh Light Sun Stick', 'yurt_disi', 'Google AI Modu: yalnız yurt dışında'),
    ('AHA 8.05% Toner', 'var', 'Google AI Modu: Trendyol ve Frankly Türkiye sitesi'),
    ('CICA 80', 'var', 'Google AI Modu: Trendyol'),
    ('Closer Pore Minimizing Semi Gel Mask', 'adi_degisti', 'Google AI Modu: yerini Closer kağıt maske aldı (kağıt maske kapsam dışı)'),
    ('Beet Energy Ampoule', 'yurt_disi', 'Google AI Modu: Türkiye\'de stok dışı / yalnız yurt dışı'),
    ('Urea 9.9', 'var', 'Eczane sitelerinde satışta'),
    ('Magic Foam', 'var', 'Eczane sitelerinde ve Watsons\'ta satışta'),
    ('Buffet + Copper', 'adi_degisti', 'Yeni adı Multi-Peptide + Copper Peptides 1% Serum (Türkiye\'de satışta)'),
    ('Retinol 0.2% In Squalane', 'dogrulanamadi', 'Google AI Modu satışta diyor; Türkiye mağaza listelerinde bulunamadı'),
    ('Retinol 0.5% In Squalane', 'yurt_disi', 'Google AI Modu: yalnız yurt dışı (mevzuat)'),
    ('Retinol 1% In Squalane', 'yurt_disi', 'Google AI Modu: yalnız yurt dışı (mevzuat)'),
    ('Marula Oil', 'dogrulanamadi', 'Google AI Modu satışta diyor; Türkiye mağaza listelerinde bulunamadı'),
    ('L-Ascorbic Acid Powder', 'dogrulanamadi', 'Google AI Modu satışta diyor; Türkiye mağaza listelerinde bulunamadı'),
    ('Moroccan Argan Oil', 'dogrulanamadi', 'Google AI Modu satışta diyor; Türkiye mağaza listelerinde bulunamadı'),
    ('Rose Hip Seed Oil', 'dogrulanamadi', 'Google AI Modu satışta diyor; Türkiye mağaza listelerinde bulunamadı'),
    ('Ascorbyl Tetraisopalmitate', 'yurt_disi', 'Google AI Modu: yalnız yurt dışı'),
    ('Granactive Retinoid 2% Emulsion', 'dogrulanamadi', 'Google AI Modu satışta diyor; Türkiye mağaza listelerinde bulunamadı'),
    ('Granactive Retinoid 5%', 'yurt_disi', 'Google AI Modu: yalnız yurt dışı'),
    ('Lactic Acid 10%', 'var', 'Türkiye mağazalarında satışta'),
    ('Heartleaf Calming Cream', 'var', 'Eczane sitelerinde satışta'),
    ('Cellular Hydration Barrier Repair Cream', 'dogrulanamadi', 'Google AI Modu satışta diyor (Beymen, eczane); mağaza listelerinde bulunamadı'),
    ('Cellular Hydration Barrier Repair Sleeping', 'dogrulanamadi', 'Google AI Modu satışta diyor; mağaza listelerinde bulunamadı'),
    ('Correct And Protect Serum', 'var', 'Eczane sitelerinde satışta'),
    ('Essential-c Overnight', 'dogrulanamadi', 'Google AI Modu satışta diyor (Beymen, eczane); mağaza listelerinde bulunamadı'),
    ('Heartleaf Soothing Face Cleanser', 'var', 'Eczane sitelerinde satışta'),
    ('Double Cleansing Balm', 'dogrulanamadi', 'Google AI Modu satışta diyor; mağaza listelerinde bulunamadı'),
    ('Clear Coat', 'dogrulanamadi', 'Google AI Modu satışta diyor; mağaza listelerinde bulunamadı'),
    ('Concentrated Hand Cream', 'var', 'Google AI Modu: eczanelerde satışta'),
    ('Very High Protection Fluid', 'var', 'Google AI Modu: eczanelerde satışta'),
    ('Intensive Revitalizing Mask', 'kalkti', 'Google AI Modu: üretimden kalktı'),
]
out = []
for r in csv.DictReader(io.open('analiz/guncel/_tr_pazar.csv', encoding='utf-8-sig')):
    if r['tr_sonuc'] != 'yok':
        continue
    k = [x for x in KARAR if x[0].lower() in r['ad'].lower()]
    if k:
        out.append([r['urun_id'], k[0][1], k[0][2]])
    else:
        out.append([r['urun_id'], 'yurt_disi', 'Türkiye mağazalarında ve Trendyol\'da bulunamadı'])
with io.open('analiz/guncel/_tr_pazar_ai.csv', 'w', encoding='utf-8-sig', newline='') as fo:
    w = csv.writer(fo)
    w.writerow(['urun_id', 'sonuc', 'not'])
    w.writerows(out)
import collections
print(len(out), collections.Counter(x[1] for x in out))
