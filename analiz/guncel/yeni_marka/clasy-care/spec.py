# -*- coding: utf-8 -*-
# Clasy Care (Türk markası) — 26.10.2026. Kaynak: markanın sitesi clasycare.com (Shopify), Watsons, Trendyol.
# Markanın sitesinde, Watsons'ta ve Trendyol'da bulunan bütün fotoğraflar sahneli / yazılı (bitki, el, renkli zemin, reklam metni).
MARKA = 'Clasy Care'
MAGAZA = 'Watsons, Trendyol, clasycare.com'
S = 'Satışta; markanın sitesi, Watsons, Trendyol, Hepsiburada ve eczane sitelerindeki bütün fotoğraflar sahneli, renkli zeminli ya da yazılı'
U = [
    ('Clasy Care Face Up Skin Restorative Cream', 'Nemlendirici', 'teslim', 'ec/Cla01_0_0.jpg', 'Kutu + ürün fotoğrafından yalnız ürün kesildi', {'kaynak': 'Dermoeczanem', 'sayfa': 'https://www.dermoeczanem.com/clasy-care-face-up-skin-restorative-cream-40-ml', 'kirp': '446,60,680,775'}),
    ('Clasy Care Face Up Skin Spot Cream', 'Nemlendirici', 'teslim', 'watsons/Cla02.png', 'Watsons\'ta "Face Up Skin Leke Kremi 40 ml"', {'kaynak': 'Watsons', 'sayfa': 'https://www.watsons.com.tr/clasy-care-face-up-skin-leke-kremi-40-ml/p/BP_1450372'}),
    ('Clasy Care Face Up Skin Under Eye Cream', 'Göz Kremi', 'teslim', 'ec/Cla03_0_0.jpg', 'Kutu + ürün fotoğrafından yalnız ürün kesildi', {'kaynak': 'Dermoeczanem', 'sayfa': 'https://www.dermoeczanem.com/clasy-care-face-up-skin-under-eye-cream-40-ml-1', 'kirp': '441,75,665,765'}),
    ('Clasy Care Restorative Serum', 'Serum', 'teslim', 'rembg/Cla04.png', 'Pembe zemin beyazlatıldı; kaynak küçük olduğu için Real-ESRGAN ile 2x büyütüldü. Kaynak görselde arka plan ve süs yapay zekâyla (BiRefNet) temizlendi (beyaz zemin, kare)', {'kaynak': 'clasycare.com (yapay zekâyla temizlendi)'}),
    ('Clasy Care Radiant Eye Contour Serum', 'Göz Kremi', 'teslim', 'rembg/Cla05.png', 'Yeşil zemin beyazlatıldı; kaynak küçük olduğu için Real-ESRGAN ile 2x büyütüldü. Kaynak görselde arka plan ve süs yapay zekâyla (BiRefNet) temizlendi (beyaz zemin, kare)', {'kaynak': 'clasycare.com (yapay zekâyla temizlendi)'}),
    ('Clasy Care Exfoliating AHA-BHA Peeling Serum', 'Peeling', 'teslim', 'gemini/Cla06.png', 'Elde tutulmuş reklam görselinden şişe çıkarıldı; etiket metni satır satır verilerek yeniden üretildi. Kaynak görsel Gemini ile formata çevrildi (beyaz zemin); etiket orijinalle karşılaştırıldı', {'kaynak': 'clasycare.com (Gemini ile formata çevrildi)'}),
    ('Clasy Care Leke Karşıtı Niasinamid ve Hyaluronik Asit Tonik', 'Tonik', 'teslim', 'rembg/Cla07.png', 'Sahneli (banyo tezgâhı) görselden şişe ayrıldı. Kaynak görselde arkasındaki kutu yapay zekâyla (SAM) ayrıldı (beyaz zemin, kare)', {'kaynak': 'clasycare.com (yapay zekâyla temizlendi)'}),
    ('Clasy Care Onarıcı Yüz Temizleme Jeli (Kuru ve Karma Ciltler)', 'Temizleyici', 'teslim', 'gemini/Cla08.png', 'Sahneli (bitki önünde) görselden şeffaf şişe çıkarıldı. Kaynak görsel Gemini ile formata çevrildi (beyaz zemin); etiket orijinalle karşılaştırıldı', {'kaynak': 'clasycare.com (Gemini ile formata çevrildi)'}),
    ('Clasy Care Cilt Beyazlatıcı Ton Eşitleyici Krem', 'Nemlendirici', 'teslim', 'watsons/Cla09.png', 'Ambalajda "Pigment Corrector Albanian Formule" (markanın sitesinde "Leke Karşıtı ve Cilt Tonu Eşitleyici Arnavut Formülü"). Tüpün altında hafif yumuşak gölge var', {'kaynak': 'Watsons', 'sayfa': 'https://www.watsons.com.tr/clasy-care-cilt-beyazlatici-ton-esitleyici-krem-100-ml/p/BP_1450393'}),
    ('Clasy Care Leke Karşıtı ve Cilt Tonu Eşitleyici Arnavut Formülü Krem', 'Nemlendirici', 'elendi', '', 'Kopya: "Clasy Care Cilt Beyazlatıcı Ton Eşitleyici Krem" ile aynı ürün (ambalajda Pigment Corrector Albanian Formule, 100 ml)'),
    ('Clasy Care Ölü Deriye Karşı Kil Maskesi', 'Maske', 'teslim', 'rembg/Cla11.png', 'Reklam görselindeki tüp ayrıldı. Kaynak görselde arkasındaki kutu yapay zekâyla (SAM) ayrıldı (beyaz zemin, kare)', {'kaynak': 'clasycare.com (yapay zekâyla temizlendi)'}),
    ('Clasy Care Aloe Vera Gel Mask', 'Maske', 'bekle', '', 'Bütün görsellerde ürünün üstünde reklam yazısı var; yapay zekâyla temizlemede de yazı ürünle birleşiyor'),
    ('Clasy Care Face Up Skin Acne Cream, Anti Blackhead & Acne Serum, Sivilce Karşıtı Yüz Temizleme Jeli, AHA BHA Siyah Nokta Toniği', 'Diğer', 'elendi', '', 'Kapsam dışı: akne ürünü (Şeyma kuralı)'),
    ('Clasy Care BB krem, el, ayak, vücut, saç, intim ve deodorant ürünleri', 'Diğer', 'elendi', '', 'Kapsam dışı: yüz bakımı değil'),
]
