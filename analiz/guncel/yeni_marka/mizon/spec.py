# -*- coding: utf-8 -*-
# Mizon — 26.10.2026. Türkiye'de Watsons ve Trendyol'da satılıyor. Fotoğraflar Trendyol ilanlarından.
MARKA = 'Mizon'
MAGAZA = 'Watsons, Trendyol'
def T(raf, sayfa, kirp=''):
    d = {'kaynak': 'Trendyol (Mizon ilanı)', 'raf': raf, 'sayfa': 'https://www.trendyol.com' + sayfa}
    if kirp:
        d['kirp'] = kirp
    return d
W = "Watsons'ta satışta; fotoğrafı yalnız Watsons'ta (otomatik indirmeye kapalı) — sonraki turda alınacak"
U = [
    ('Mizon Snail Repair Eye Cream', 'Göz Kremi', 'teslim', 'ty_18.jpg', '', T('Mizon Snail Repair Eye Cream Tube 15 ml', '/mizon/mizon-snail-repair-eye-cream-tube-yaslanma-karsiti-tup-goz-kremi-15-ml-h3447axns-p-1100622170')),
    ('Mizon Only One Eye Cream For Face', 'Göz Kremi', 'teslim', 'ty_19.jpg', 'Fotoğraftaki yan ikonlar kesildi', T('Mizon Only One Eye Cream For Face 30 ml', '/mizon/only-one-eye-cream-for-face-aydinlatici-goz-cevresi-bakim-kremi-30-ml-g7365axns-p-6761787', 'orta')),
    ('Mizon White Flower Snow Cream', 'Nemlendirici', 'teslim', 'ty_22.jpg', '', T('Mizon White Flower Snow Cream Beyazlatıcı & Işıltı Artırıcı Krem', '/mizon/white-flower-snow-cream-beyazlatici-isilti-artirici-krem-h3449axns-p-68201370')),
    ('Mizon Peptide Ampoule Cream', 'Nemlendirici', 'teslim', 'ty_24.jpg', '', T('Mizon Peptide Ampoule Cream Yaşlanma Karşıtı Peptit Ampul Kremi', '/mizon/peptide-ampoule-cream-yaslanma-karsiti-peptit-ampul-kremi-h8791axns-p-5994359')),
    ('Mizon 7 Vegan Peptide Booster Serum', 'Serum', 'teslim', 'watsons/M05.png', 'Watsons fotoğrafındaki ad şeridi / ikon / çıkartma dışarıda bırakıldı', {'kaynak': 'Watsons', 'raf': 'Mizon 7 Vegan Peptit Booster Serum 150 ml', 'sayfa': 'https://www.watsons.com.tr/mizon-7-vegan-peptit-booster-serum-150-ml/p/BP_1485330', 'magaza': 'Watsons, Trendyol'}),
    ('Mizon Collagen Power Firming Eye Cream', 'Göz Kremi', 'teslim', 'watsons/M06.png', 'Watsons fotoğrafındaki ad şeridi / ikon / çıkartma dışarıda bırakıldı', {'kaynak': 'Watsons', 'raf': 'Mizon Collagen Power Firming Göz Kremi 25 ml', 'sayfa': 'https://www.watsons.com.tr/mizon-collagen-power-firming-goz-kremi-25-ml/p/BP_1485344', 'magaza': 'Watsons, Trendyol'}),
    ('Mizon Collagen Power Firming Cream', 'Nemlendirici', 'teslim', 'watsons/M07.png', 'Watsons görseli kaynağında hafif yumuşak. Watsons fotoğrafındaki ad şeridi / ikon / çıkartma dışarıda bırakıldı', {'kaynak': 'Watsons', 'raf': 'Mizon Collagen Power Firming Krem 50 ml', 'sayfa': 'https://www.watsons.com.tr/mizon-collagen-power-firming-krem-50-ml/p/BP_1485337', 'magaza': 'Watsons, Trendyol'}),
    ('Mizon Snail Repair Perfect Cream', 'Nemlendirici', 'teslim', 'watsons/M08.png', 'Watsons görseli kaynağında hafif yumuşak. Watsons fotoğrafındaki ad şeridi / ikon / çıkartma dışarıda bırakıldı', {'kaynak': 'Watsons', 'raf': 'Mizon Snail Repair Perfect Krem 50 ml', 'sayfa': 'https://www.watsons.com.tr/mizon-snail-repair-perfect-krem-50-ml/p/BP_1485323', 'magaza': 'Watsons, Trendyol'}),
    ('Mizon All In One Snail Repair Cream', 'Nemlendirici', 'teslim', 'watsons/M09.png', 'Watsons fotoğrafındaki ad şeridi / ikon / çıkartma dışarıda bırakıldı', {'kaynak': 'Watsons', 'raf': 'Mizon All In One Snail Repair Krem 35 ml', 'sayfa': 'https://www.watsons.com.tr/mizon-all-in-one-snail-repair-krem-35-ml/p/BP_1485309', 'magaza': 'Watsons, Trendyol'}),
    ('Mizon Hyalugen Çift Fazlı Mist', 'Tonik', 'teslim', 'watsons/M10.png', 'Watsons fotoğrafındaki ad şeridi / ikon / çıkartma dışarıda bırakıldı', {'kaynak': 'Watsons', 'raf': 'Mizon Hyalugen Çift Fazlı Mist 100 ml', 'sayfa': 'https://www.watsons.com.tr/mizon-hyalugen-cift-fazli-mist-100ml/p/BP_1485351', 'magaza': 'Watsons, Trendyol'}),
    ('Mizon Snail Repair Intensive Gold Eye Gel Patch', 'Maske', 'elendi', '', 'Kapsam dışı: göz altı jel pedi (kağıt maske türü; Şeyma kuralı)'),
    ('Mizon Snail Repair Intensive BB Cream', 'Diğer', 'elendi', '', 'Kapsam dışı: makyaj (BB krem)'),
]
