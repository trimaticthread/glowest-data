# -*- coding: utf-8 -*-
"""Frudia / Mizon: yalniz Watsons'ta fotografi olan urunler (26.10.2026). Uygulamanin tarayicisinda Watsons gorseli dogal
cozunurlukte parca parca kaydedildi, birlestirildi; ad seridi / ikon / cikartma disarida birakildi (frudia|mizon/watsons/*.png).
Bu betik spec.py'lerdeki 'bekle' satirlarini teslim satirlarina cevirir."""
import io, re
W = 'https://www.watsons.com.tr/'
F = {  # urun adi -> (dosya, Watsons'taki ad, sayfa, stokta mi)
 'Frudia Blueberry Hydrating Toner': ('F10', 'Frudia Blueberry Nemlendirici Tonik 195 ml', 'frudia-blueberry-nemlendirici-tonik-195-ml/p/BP_163961', 1),
 'Frudia Blueberry Hydrating Serum': ('F11', 'Frudia Blueberry Nemlendirici Serum 50 g', 'frudia-blueberry-nemlendirici-serum-50-g/p/BP_167704', 1),
 'Frudia Blueberry Hydrating Cream': ('F12', 'Frudia Blueberry Nemlendirici Krem 55 g', 'frudia-blueberry-nemlendirici-krem-55-g/p/BP_163972', 1),
 'Frudia Blueberry Intensive Hydrating Cream': ('F13', 'Frudia Blueberry Yoğun Nemlendirici Krem 55 g', 'frudia-blueberry-yogun-nemlendirici-krem-55-g/p/BP_1299179', 1),
 'Frudia Blueberry Hydrating Light Sun Cream SPF50+': ('F14', 'Frudia Blueberry Nemlendirici Hafif Yapılı Yüz Güneş Kremi SPF50+ PA++++ 50 g', 'frudia-blueberry-nemlendirici-hafif-yapili-yuz-gunes-kremi-spf50-pa-50g/p/BP_1485148', 1),
 'Frudia Green Grape Pore Control Toner': ('F15', 'Frudia Green Grape Gözenek Kontrol Tonik 195 ml', 'frudia-green-grape-gozenek-kontrol-tonik-195-ml/p/BP_163960', 1),
 'Frudia Green Grape Pore Control Serum': ('F16', 'Frudia Green Grape Gözenek Kontrol Serum 50 g', 'frudia-green-grape-gozenek-kontrol-serum-50-g/p/BP_163971', 1),
 'Frudia Green Grape Pore Control Cleansing Foam': ('F17', 'Frudia Green Grape Köpük Gözenek Kontrol Temizleyici 145 ml', 'frudia-green-grape-kopuk-gozenek-kontrol-temizleyici-145-ml/p/BP_163962', 1),
 'Frudia Pomegranate Nutri-Moisturizing Toner': ('F18', 'Frudia Pomegranate Besleyici ve Kırışıklık Karşıtı Tonik 195 ml', 'frudia-pomegranate-besleyici-ve-kirisiklik-karsiti-tonik-195-ml/p/BP_163959', 0),
 'Frudia Pomegranate Nutri-Moisturizing Serum': ('F19', 'Frudia Pomegranate Besleyici ve Kırışıklık Karşıtı Serum 50 g', 'frudia-pomegranate-besleyici-ve-kirisiklik-karsiti-serum-50-g/p/BP_167703', 0),
 'Frudia Pomegranate Nutri-Moisturizing Eye Cream': ('F20', 'Frudia Pomegranate Besleyici ve Kırışıklık Karşıtı Göz Kremi 40 ml', 'frudia-pomegranate-besleyici-ve-kirisiklik-karsiti-goz-kremi-40-ml/p/BP_1269569', 1),
 'Frudia Citrus Brightening Toner': ('F21', 'Frudia Citrus Aydınlatıcı Tonik 195 ml', 'frudia-citrus-aydinlatici-tonik-195-ml/p/BP_163958', 0),
 'Frudia Citrus Brightening Serum': ('F22', 'Frudia Citrus Aydınlatıcı Serum 50 g', 'frudia-citrus-aydinlatici-serum-50-gr/p/BP_167702', 1),
 'Frudia Citrus Brightening Cream': ('F23', 'Frudia Citrus Aydınlatıcı Krem 55 g', 'frudia-citrus-aydinlatici-krem-55-g/p/BP_163969', 1),
 'Frudia Citrus Brightening Micro Cleansing Foam': ('F24', 'Frudia Citrus Aydınlatıcı Temizleyici 145 ml', 'frudia-aydinlatici-micro-temizleyici-145-ml/p/BP_167707', 1),
 'Frudia My Orchard Cleansing Foam (Şeftali, Açai Üzümü, Shea Yağı)': ('F25b', 'Frudia My Orchard Temizleme Köpüğü Açai Üzüm 120 ml', 'frudia-my-orchard-temizleme-kopugu-acai-uzum-120-ml/p/BP_1390676', 0),
 'Frudia UV Shield Moisture Sun Cream SPF50+': ('F26', 'Frudia UV Shield Nemlendirici Yüz Güneş Kremi SPF50+ PA++++ 50 g', 'frudia-uv-shield-nemlendirici-yuz-gunes-kremi-spf50-pa-50g/p/BP_1323532', 1),
 'Mizon 7 Vegan Peptide Booster Serum': ('M05', 'Mizon 7 Vegan Peptit Booster Serum 150 ml', 'mizon-7-vegan-peptit-booster-serum-150-ml/p/BP_1485330', 1),
 'Mizon Collagen Power Firming Eye Cream': ('M06', 'Mizon Collagen Power Firming Göz Kremi 25 ml', 'mizon-collagen-power-firming-goz-kremi-25-ml/p/BP_1485344', 1),
 'Mizon Collagen Power Firming Cream': ('M07', 'Mizon Collagen Power Firming Krem 50 ml', 'mizon-collagen-power-firming-krem-50-ml/p/BP_1485337', 1),
 'Mizon Snail Repair Perfect Cream': ('M08', 'Mizon Snail Repair Perfect Krem 50 ml', 'mizon-snail-repair-perfect-krem-50-ml/p/BP_1485323', 1),
 'Mizon All In One Snail Repair Cream': ('M09', 'Mizon All In One Snail Repair Krem 35 ml', 'mizon-all-in-one-snail-repair-krem-35-ml/p/BP_1485309', 1),
 'Mizon Hyalugen Çift Fazlı Mist': ('M10', 'Mizon Hyalugen Çift Fazlı Mist 100 ml', 'mizon-hyalugen-cift-fazli-mist-100ml/p/BP_1485351', 1),
}
NOT = {'F25b': 'Üç çeşidi var (şeftali, açai üzümü, shea yağı); fotoğraf açai üzümlü olan. ',
       'F19': 'Watsons görseli kaynağında hafif yumuşak. ', 'F20': 'Watsons görseli kaynağında hafif yumuşak. ',
       'M07': 'Watsons görseli kaynağında hafif yumuşak. ', 'M08': 'Watsons görseli kaynağında hafif yumuşak. '}
for sl in ('frudia', 'mizon'):
    p = 'analiz/guncel/yeni_marka/%s/spec.py' % sl
    L = io.open(p, encoding='utf-8').read().split('\n')
    n = 0
    for i, l in enumerate(L):
        m = re.match(r"    \('(.+?)', '([^']+)', 'bekle', '', W", l) or re.match(r'    \("(.+?)", \'([^\']+)\', \'bekle\', \'\', W', l)
        if m and m.group(1) in F:
            d, raf, s, st = F[m.group(1)]
            nt = NOT.get(d, '') + 'Watsons fotoğrafındaki ad şeridi / ikon / çıkartma dışarıda bırakıldı' + ('' if st else "; Watsons'ta şu an stokta yok (Gelince Haber Ver)")
            ek = {'kaynak': 'Watsons', 'raf': raf, 'sayfa': W + s, 'magaza': 'Watsons, Trendyol'}
            L[i] = '    (%r, %r, \'teslim\', %r, %r, %r),' % (m.group(1), m.group(2), 'watsons/%s.png' % d, nt, ek)
            n += 1
    io.open(p, 'w', encoding='utf-8').write('\n'.join(L))
    print(sl, n)
