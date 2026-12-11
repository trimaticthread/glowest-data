# -*- coding: utf-8 -*-
# Bioderma — 26.10.2026. Uygulamada 88 ürünü var; burada yalnız Bioderma Türkiye sitesinde (bioderma.com.tr) olup uygulamada OLMAYAN
# yüz bakım ürünleri. Fotoğraflar resmi siteden.
MARKA = 'Bioderma'
MAGAZA = 'eczaneler, Watsons, bioderma.com.tr'
def R(raf, sayfa):
    return {'kaynak': 'Bioderma Türkiye (resmi site)', 'raf': raf, 'sayfa': 'https://www.bioderma.com.tr/urunlerimiz/' + sayfa}
U = [
    ('Bioderma Hydrabio Gel Moussant', 'Temizleyici', 'teslim', 'resmi/00_2.jpg', '', R('Hydrabio Foaming Gel', 'hydrabio/foaming-gel')),
    ('Bioderma Hydrabio Serum', 'Serum', 'teslim', 'resmi/01_2.jpg', '', R('Hydrabio Serum', 'hydrabio/hydrabio-serum')),
    ('Bioderma Hydrabio Light Cream', 'Nemlendirici', 'teslim', 'resmi/02_2.jpg', '', R('Hydrabio Light Cream (normal ve karma ciltler)', 'hydrabio/light-cream')),
    ('Bioderma Hydrabio Rich Cream', 'Nemlendirici', 'teslim', 'resmi/03_2.jpg', '', R('Hydrabio Rich Cream (kuru ve çok kuru ciltler)', 'hydrabio/riche-cream')),
    ('Bioderma Sébium Pore Refiner', 'Nemlendirici', 'teslim', 'resmi/11_1.jpg', 'SINIRDA: Sébium (yağlı / karma cilt) serisi; ürün gözenek sıkılaştırıcı krem', R('Sébium Pore Refiner Gözenek Sıkılaştırıcı Krem', 'sebium/pore-refiner')),
    ('Bioderma Sébium Exfoliating Gel', 'Temizleyici', 'teslim', 'resmi/06_1.jpg', 'SINIRDA: resmi sitede "karma, yağlı ve akne eğilimli ciltler için"', R('Sébium Exfoliating Gel', 'sebium/exfoliating-gel-0')),
    ('Bioderma Sébium Mat Control', 'Nemlendirici', 'teslim', 'ec/Bio07_0_0.jpg', 'SINIRDA: Sébium (karma/yağlı cilt) serisi', {'kaynak': 'Dermoeczanem', 'sayfa': 'https://www.dermoeczanem.com/bioderma-sebium-mat-control-30ml'}),
    ('Bioderma Sébium Lotion', 'Tonik', 'teslim', 'ec/Bio08_0_0.jpg', 'SINIRDA: Sébium serisi, salisilik asitli tonik', {'kaynak': 'Dermoeczanem', 'sayfa': 'https://www.dermoeczanem.com/bioderma-sebium-lotion-gozenek-sikilastirici-tonik-200-ml'}),
    ('Bioderma Photoderm Cover Touch SPF50+', 'Güneş Kremi', 'teslim', 'ec/Bio09_0_0.jpg', 'Renkli güneş kremi; fotoğraftaki ton "very light"', {'kaynak': 'Dermoeczanem', 'sayfa': 'https://www.dermoeczanem.com/bioderma-photoderm-cover-touch-mineral-spf50-40-gr-very-light'}),
    ('Bioderma Sébium Gel Moussant, Sébium Hydra, Sébium Sensitive', 'Diğer', 'elendi', '', 'Kapsam dışı: resmi sitede "akneli ciltler / akne tedavisi" (Şeyma kuralı)'),
    ('Bioderma Sensibio AR CC Cream SPF50+, Photoderm Mineral Compact', 'Diğer', 'elendi', '', 'Kapsam dışı: makyaj (CC krem / pudra)'),
    ('Bioderma Cicabio Arnica+', 'Nemlendirici', 'elendi', '', 'Kapsam dışı: morluk / darbe sonrası bakım, yüz bakım rutini ürünü değil'),
]
