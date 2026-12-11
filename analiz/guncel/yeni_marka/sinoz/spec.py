# -*- coding: utf-8 -*-
# Sinoz (Türk markası) — 25.10.2026. Kaynak: markanın sitesi sinoz.com.tr (ürün sayfaları), Gratis (stok).
# Markanın bütün fotoğraflarında ürünün altında hafif, yumuşak bir gölge var (sert gölge değil); rozetli olanlar yerine
# Gratis fotoğrafı kullanıldı ve altındaki açıklama yazısı otomatik kesildi (kirp='oto').
MARKA = 'Sinoz'
MAGAZA = 'Gratis, Watsons, eczaneler, sinoz.com.tr'
R = lambda n, raf: {'kaynak': 'Sinoz (resmi site)', 'raf': raf, 'sayfa': 'https://www.sinoz.com.tr'}
O = {'kirp': 'oto'}
G = 'Fotoğrafta ürünün altında hafif yumuşak gölge var (markanın tüm fotoğrafları böyle)'
U = [
    ('Sinoz Pink Touch Tiger Grass Color Correcting Treatment', 'Nemlendirici', 'teslim', 'a001', G, O),
    ('Sinoz Pure Cica Tiger Grass Color Correcting Treatment', 'Nemlendirici', 'teslim', 'a006', G, O),
    ('Sinoz Pure Cica Ultra Repair Serum', 'Serum', 'teslim', 'resmi/017.jpg', G, R(17, 'Sinoz Pure Cica Ultra Onarıcı ve Besleyici Bakım Serumu 30 ml')),
    ('Sinoz Pure Cica Ultra Repair Hydrating Face Cream', 'Nemlendirici', 'teslim', 'resmi/018.jpg', G, R(18, 'Sinoz Pure Cica Yoğun Onarıcı Yatıştırıcı Nemlendirici Bakım Kremi')),
    ('Sinoz Hydrapro Intense Moisturizing Face Cream', 'Nemlendirici', 'teslim', 'resmi/010.jpg', G, R(10, 'Sinoz Hydrapro Su Bazlı 72 Saat Yoğun Nemlendirici Yüz Bakım Kremi')),
    ('Sinoz Vitamin Cocktail Moisturizer Primer Face Cream', 'Nemlendirici', 'teslim', 'resmi/026.jpg', G, R(26, 'Sinoz Vitamin Kokteyl Nemlendirici Besleyici Onarıcı Yüz Kremi')),
    ('Sinoz Anti Dark Spot Face Cream (Vitamin C %3 + Niacinamide %2)', 'Nemlendirici', 'teslim', 'resmi/012.jpg', G, R(12, 'Sinoz Leke Kremi (Vitamin C 3% + Niacinamide 2%) 40 ml')),
    ('Sinoz Vitamin C %10 Serum', 'Serum', 'teslim', 'resmi/025.jpg', G, R(25, 'Sinoz Aydınlatıcı Canlandırıcı %10 C Vitamini Yüz Serumu 30 ml')),
    ('Sinoz Retinol Liftxylane Serum', 'Serum', 'teslim', 'resmi/019.jpg', G, R(19, 'Sinoz Kırışıklık Karşıtı & Cilt Yenileyici Retinol Serum 30 ml')),
    ('Sinoz Glow Tonic (Glycolic Acid %5)', 'Tonik', 'teslim', 'resmi/005.jpg', G, R(5, 'Sinoz Gözenek Sıkılaştırıcı Arındırıcı Canlandırıcı Glow Tonik 200 ml')),
    ('Sinoz Hydrapro Facial Cleansing Gel (Kuru ve Hassas Ciltler)', 'Temizleyici', 'teslim', 'resmi/007.jpg', G, R(7, 'Sinoz Hydrapro Kuru ve Hassas Ciltler İçin Yüz Temizleme Jeli')),
    ('Sinoz Normal Ciltler İçin Yüz Temizleme Jeli', 'Temizleyici', 'teslim', 'resmi/013.jpg', G, R(13, 'Sinoz Normal Ciltler için Yüz Temizleme Jeli 400 ml')),
    ('Sinoz Perfect Purity Yüz Temizleme Yağı', 'Temizleyici', 'teslim', 'resmi/014.jpg', G, R(14, 'Sinoz Yüz Temizleme Yağı 400 ml')),
    ('Sinoz Anti Dark Spot Sunscreen SPF50+', 'Güneş Kremi', 'teslim', 'resmi/021.jpg', G, R(21, 'Sinoz Leke Karşıtı SPF50+ Güneş Kremi 50 ml')),
    ('Sinoz Pink Touch Tone Up Sunscreen SPF50+', 'Güneş Kremi', 'teslim', 'resmi/020.jpg', G, R(20, 'Sinoz Pink Touch Aydınlatıcı SPF50+ Pembe Güneş Kremi')),
    ('Sinoz Pink Touch Tone Up Fluid Sunscreen SPF50+', 'Güneş Kremi', 'teslim', 'resmi/015.jpg', G, R(15, 'Sinoz Pink Touch Anında Ton Eşitleyici Sıvı Güneş Kremi SPF50+')),
    ('Sinoz Pure Cica Tiger Grass Tone Up Fluid Sunscreen SPF50+', 'Güneş Kremi', 'teslim', 'a009', G, O),
    ('Sinoz Daily Sun Protection Fluid Sunscreen SPF50+', 'Güneş Kremi', 'teslim', 'resmi/022.jpg', G, R(22, 'Sinoz Günlük Kullanım SPF50+ Renksiz Sıvı Güneş Kremi 50 ml')),
    ('Sinoz Sebum Balance Fluid Sunscreen SPF50+', 'Güneş Kremi', 'teslim', 'resmi/024.jpg', G, R(24, 'Sinoz Yağlı Ciltlere Özel Günlük Kullanım SPF50+ Sıvı Güneş Kremi')),
    ('Sinoz Avocado Bomb Revitalizing Eye Cream', 'Göz Kremi', 'teslim', 'gemini/Sin20.png', 'Alttaki reklam yazısı kaldırıldı; kavanoz açık, içindeki krem görünüyor (bütün kaynaklarda böyle). Kaynak görsel Gemini ile formata çevrildi (beyaz zemin); etiket orijinalle karşılaştırıldı', {'kaynak': 'Gratis (Gemini ile formata çevrildi)'}),
    ('Sinoz Avocado Bomb Moisturizing Face Cream', 'Nemlendirici', 'teslim', 'rembg/Sin21.png', '"Kuru ciltler için" rozeti ve alttaki yazı kaldırıldı. Kaynak görselde arka plan ve süs yapay zekâyla (BiRefNet) temizlendi (beyaz zemin, kare)', {'kaynak': 'Gratis (yapay zekâyla temizlendi)'}),
    ('Sinoz Gözenek Sıkılaştırıcı Sebum Dengeleyici Serum, Yağlı ve Karma Ciltler İçin Temizleme Jeli', 'Diğer', 'elendi', '', 'Kapsam dışı: sivilce / akne karşıtı (Şeyma kuralı)'),
    ('Sinoz Micellar Water ürünleri', 'Temizleyici', 'elendi', '', 'Kapsam dışı: makyaj temizleme suyu (Şeyma kuralı)'),
]
