# -*- coding: utf-8 -*-
# Skin401 (Türk markası) — 26.10.2026. Kaynak: markanın sitesi skin401.com (Shopify; ürünlerin ikinci görseli kutusuz),
# Watsons ve eczanelerde satışta. Görsellerin üstündeki küçük "PETA approved" logosu otomatik kesildi (kirp='oto').
MARKA = 'Skin401'
MAGAZA = 'Watsons, eczaneler, skin401.com'
O = {'kirp': 'oto', 'kaynak': 'Skin401 (resmi site)', 'sayfa': 'https://skin401.com'}
def R(raf):
    return dict(O, raf=raf)
KUTU = 'Satışta; markanın sitesi, Watsons, Trendyol, Hepsiburada ve eczane sitelerindeki fotoğraflar kutulu ya da rozetli'
U = [
    ('Skin401 Cica Yatıştırıcı ve Ton Eşitleyici Tonik Pad', 'Ped', 'teslim', 'resmi/01_1.jpg', '', R('Skin401 Cica Yatıştırıcı ve Ton Eşitleyici Tonik Pad 100 Adet')),
    ('Skin401 Nazik Nemlendirici Yüz Temizleme Jeli', 'Temizleyici', 'teslim', 'resmi/07_1.jpg', '', R('Skin401 Nazik Nemlendirici Yüz Temizleme Jeli 200 ml')),
    ('Skin401 Pirinç Özlü Aydınlatıcı Yüz Temizleme Jeli', 'Temizleyici', 'teslim', 'resmi/35_1.jpg', '', R('Skin401 Pirinç Özlü Aydınlatıcı Yüz Temizleme Jeli 200 ml')),
    ('Skin401 Kalendula Arındırıcı Temizleme Yağı', 'Temizleyici', 'teslim', 'resmi/21_1.jpg', '', R('Skin401 Kalendula Arındırıcı Temizleme Yağı 200 ml')),
    ('Skin401 BHA Arındırıcı Yüz Temizleme Jeli', 'Temizleyici', 'teslim', 'resmi/10_1.jpg', 'SINIRDA: BHA\'lı arındırıcı temizleyici', R('Skin401 BHA Arındırıcı Yüz Temizleme Jeli 200 ml')),
    ('Skin401 %5 Glikolik Asit AHA Aydınlatıcı Tonik', 'Tonik', 'teslim', 'resmi/09_1.jpg', '', R('Skin401 %5 Glikolik Asit AHA Aydınlatıcı Tonik 200 ml')),
    ('Skin401 %2 Salisilik Asit BHA Arındırıcı Tonik', 'Tonik', 'teslim', 'resmi/08_1.jpg', 'SINIRDA: salisilik asitli arındırıcı tonik', R('Skin401 %2 Salisilik Asit BHA Arındırıcı Tonik 200 ml')),
    ('Skin401 Rice Glow Pirinç Özlü Aydınlatıcı ve Dengeleyici Tonik', 'Tonik', 'teslim', 'resmi/34_1.jpg', '', R('Skin401 Rice Glow Pirinç Özlü Aydınlatıcı ve Dengeleyici Tonik 200 ml')),
    ('Skin401 %2 Alfa Arbutin Leke Karşıtı ve Ton Eşitleyici Serum', 'Serum', 'teslim', 'resmi/11_1.jpg', '', R('Skin401 %2 Alfa Arbutin Leke Karşıtı ve Ton Eşitleyici Serum 30 ml')),
    ('Skin401 %10 Niasinamid Dengeleyici ve Aydınlatıcı Serum', 'Serum', 'teslim', 'resmi/12_1.jpg', '', R('Skin401 %10 Niasinamid Dengeleyici ve Aydınlatıcı Serum 30 ml')),
    ('Skin401 %10 C Vitamini Aydınlatıcı Serum', 'Serum', 'teslim', 'resmi/13_1.jpg', '', R('Skin401 %10 C Vitamini Aydınlatıcı Serum 30 ml')),
    ('Skin401 %10 AHA + %2 BHA Peeling Serum', 'Peeling', 'teslim', 'resmi/14_1.jpg', '', R('Skin401 %10 AHA + %2 BHA Peeling Serum 30 ml')),
    ('Skin401 %5 Azelaik Asit Yatıştırıcı Günlük Bakım Serumu', 'Serum', 'teslim', 'resmi/24_1.jpg', 'SINIRDA: azelaik asit; markada "blemish relief"', R('Skin401 %5 Azelaik Asit Yatıştırıcı Günlük Bakım Serumu 30 ml')),
    ('Skin401 Rice Glow Pirinç Özlü Aydınlatıcı Serum', 'Serum', 'teslim', 'resmi/36_1.jpg', '', R('Skin401 Rice Glow Pirinç Özlü Aydınlatıcı Serum 30 ml')),
    ('Skin401 %5 Kafein Şişlik Görünümü Karşıtı Göz Çevresi Serumu', 'Göz Kremi', 'teslim', 'resmi/17_1.jpg', '', R('Skin401 %5 Kafein Şişlik Görünümü Karşıtı Göz Çevresi Serumu 30 ml')),
    ('Skin401 Traneksamik Asit + Retinol Koyu Halka Karşıtı Göz Çevresi Kremi', 'Göz Kremi', 'teslim', 'resmi/29_1.jpg', '', R('Skin401 Traneksamik Asit + Retinol Koyu Halka Karşıtı Göz Çevresi Kremi 20 ml')),
    ('Skin401 Bakuchiol + Multipeptit Sıkılaştırıcı Yaşlanma Karşıtı Krem', 'Nemlendirici', 'teslim', 'resmi/15_1.jpg', '', R('Skin401 Bakuchiol + Multipeptit Sıkılaştırıcı Yaşlanma Karşıtı Bakım Kremi 50 ml')),
    ('Skin401 Niasinamid Aydınlatıcı ve Nemlendirici Krem', 'Nemlendirici', 'teslim', 'resmi/16_1.jpg', '', R('Skin401 Niasinamid Aydınlatıcı ve Nemlendirici Krem 50 ml')),
    ('Skin401 Cica Centella Yatıştırıcı ve Bariyer Destekleyici Krem', 'Nemlendirici', 'teslim', 'resmi/18_1.jpg', '', R('Skin401 Cica Centella Yatıştırıcı ve Bariyer Destekleyici Krem 50 ml')),
    ('Skin401 Yoğun Nemlendirici ve Bariyer Destekleyici Krem', 'Nemlendirici', 'teslim', 'resmi/19_1.jpg', '', R('Skin401 Yoğun Nemlendirici ve Bariyer Destekleyici Krem 50 ml')),
    ('Skin401 Pirinç Özlü Besleyici ve Nemlendirici Krem', 'Nemlendirici', 'teslim', 'resmi/37_1.jpg', '', R('Skin401 Pirinç Özlü Besleyici ve Nemlendirici Krem 50 ml')),
    ('Skin401 Salisilik Asit + Kömür Arındırıcı Kil Maskesi', 'Maske', 'teslim', 'resmi/31_1.jpg', 'SINIRDA: salisilik asitli arındırıcı maske', R('Skin401 Salisilik Asit + Kömür Arındırıcı Kil Maskesi 75 ml')),
    ('Skin401 %10 Azelaik Asit Yoğun Bakım Jel Serum', 'Serum', 'teslim', 'hb/Ski23_0_0.jpg', 'SINIRDA: azelaik asit. Üstteki "PETA approved" logosu kesildi', {'kaynak': 'Hepsiburada', 'raf': 'SKIN401 Pro %10 Azelaik Asit Yoğun Bakım Jel Serum 30 ml', 'sayfa': 'https://www.hepsiburada.com/skin401-pro-10-azelaik-asit-yogun-bakim-jel-serum-30-ml-pm-HBC0000IYCKW2', 'kirp': 'oto'}),
    ('Skin401 %2 Hyalüronik Asit + Peptit Yoğun Nemlendirici Serum', 'Serum', 'teslim', 'ty2/Ski24_0_1.jpg', 'Üstteki "PETA approved" logosu kesildi', {'kaynak': 'Trendyol', 'sayfa': 'https://www.trendyol.com/skin401/yenileyici-ve-yogun-nemlendirici-2-hyaluronik-asit-peptit-serum-30ml-p-772564985', 'kirp': 'oto'}),
    ('Skin401 %0,3 Retinol Yenileyici ve Sıkılaştırıcı Serum', 'Serum', 'teslim', 'ty2/Ski25_0_1.jpg', 'Üstteki "PETA approved" logosu kesildi', {'kaynak': 'Trendyol', 'sayfa': 'https://www.trendyol.com/skin401/0-3-retinol-gece-serumu-30-ml-kirisiklik-karsiti-cilt-yenileyici-ve-puruzsuzlestirici-p-788013946', 'kirp': 'oto'}),
    ('Skin401 Hyalüronik Asit + Seramid Yoğun Nemlendirici Göz Çevresi Kremi', 'Göz Kremi', 'bekle', '', 'Kavanoz görselde çok küçük ve kutunun önünde; yapay zekâ yalnız kapağı ayırabildi'),
    ('Skin401 Hydra Care Yoğun Nemlendirici Yüz ve Vücut Kremi', 'Nemlendirici', 'teslim', 'ec/Ski27_1_0.jpg', 'Kutu + ürün fotoğrafından yalnız ürün kesildi', {'kaynak': 'Dermoeczanem', 'sayfa': 'https://www.dermoeczanem.com/skin401-hydra-care-yogun-nemlendirici-yuz-ve-vucut-losyonu-100-ml', 'kirp': '440,15,660,785'}),
    ('Skin401 Meyve Enzimli Aydınlatıcı ve Pürüzsüzleştirici Jel Maske', 'Maske', 'bekle', '', 'Kavanoz kutunun önünde; yapay zekâyla ayırmada etiket kenarları bozuldu'),
    ('Skin401 SPF 50+ Leke Görünümü Karşıtı Güneş Kremi', 'Güneş Kremi', 'teslim', 'hb/Ski29_0_2.jpg', 'Üstteki "PETA approved" logosu kesildi', {'kaynak': 'Hepsiburada', 'raf': 'SKIN401 Aloe Vera Nemlendiricili Leke Karşıtı Güneş Kremi SPF 50+ 50 ml', 'sayfa': 'https://www.hepsiburada.com/skin401-spf-50-leke-karsiti-aloe-vera-nemlendiricili-gunes-kremi-50-ml-pm-HBC00004G5CQF', 'kirp': 'oto'}),
    ('Skin401 SPF 50+ Hydra-Fresh Nemlendirici Güneş Kremi', 'Güneş Kremi', 'teslim', 'hb/Ski30_1_1.jpg', 'Üstteki "PETA approved" logosu kesildi', {'kaynak': 'Hepsiburada', 'raf': 'SKIN401 SPF50+ Hydra-Fresh Sunscreen Nemlendirici & Tazeleyici Güneş Kremi 50 ml', 'sayfa': 'https://www.hepsiburada.com/skin401-spf50-hydra-fresh-sunscreen-nemlendirici-tazeleyici-gunes-kremi-50-ml-pm-HBC0000KIO9VN', 'kirp': 'oto'}),
    ('Skin401 SPF 50+ Mineral Filtreli Güneş Kremi', 'Güneş Kremi', 'teslim', 'hb/Ski31_0_0.jpg', 'İkili set fotoğrafından yalnız mineral filtreli olan kesildi', {'kaynak': 'Hepsiburada', 'raf': 'SKIN401 Mineral Filtreli Güneş Kremi SPF 50+ 50 ml', 'sayfa': 'https://www.hepsiburada.com/skin401-renk-esitleyici-ve-mineral-filtreli-gunes-kremi-seti-pm-HBC00006DP3V4', 'kirp': '796,150,1460,1500'}),
    ('Skin401 SPF 50+ Pink Tone-Up Pembe Ton Eşitleyici Güneş Kremi', 'Güneş Kremi', 'teslim', 'hb/Ski31_0_0.jpg', 'İkili set fotoğrafından yalnız pembe ton eşitleyici olan kesildi', {'kaynak': 'Hepsiburada', 'raf': 'SKIN401 Pink Tone-Up Renk Eşitleyici Güneş Kremi SPF 50+ 50 ml', 'sayfa': 'https://www.hepsiburada.com/skin401-renk-esitleyici-ve-mineral-filtreli-gunes-kremi-seti-pm-HBC00006DP3V4', 'kirp': '40,150,712,1500'}),
    ('Skin401 BB krem, dudak ve kaş-kirpik ürünleri', 'Diğer', 'elendi', '', 'Kapsam dışı: makyaj / dudak / kaş-kirpik ürünü'),
]
