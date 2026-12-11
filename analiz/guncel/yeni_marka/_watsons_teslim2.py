# -*- coding: utf-8 -*-
"""Watsons prd-front görselleri (uygulama tarayıcısında 1,28x gösterilip üst üste binen zoom parçalarıyla doğal çözünürlükte
kaydedildi, 26.10.2026) -> spec'lerde bekle satırlarını teslime çevirir; Clasy Care kopya kaydını eler."""
import io, re
W = 'https://www.watsons.com.tr'
T = [
 ('clasy-care', 'Clasy Care Face Up Skin Spot Cream', 'teslim', 'watsons/Cla02.png', 'Watsons\'ta "Face Up Skin Leke Kremi 40 ml"', '/clasy-care-face-up-skin-leke-kremi-40-ml/p/BP_1450372'),
 ('clasy-care', 'Clasy Care Cilt Beyazlatıcı Ton Eşitleyici Krem', 'teslim', 'watsons/Cla09.png', 'Ambalajda "Pigment Corrector Albanian Formule" (markanın sitesinde "Leke Karşıtı ve Cilt Tonu Eşitleyici Arnavut Formülü"). Tüpün altında hafif yumuşak gölge var', '/clasy-care-cilt-beyazlatici-ton-esitleyici-krem-100-ml/p/BP_1450393'),
 ('clasy-care', 'Clasy Care Leke Karşıtı ve Cilt Tonu Eşitleyici Arnavut Formülü Krem', 'elendi', '', 'Kopya: "Clasy Care Cilt Beyazlatıcı Ton Eşitleyici Krem" ile aynı ürün (ambalajda Pigment Corrector Albanian Formule, 100 ml)', ''),
 ('neutrogena', 'Neutrogena Hydro Boost Hyaluronik Konsantre Serum', 'teslim', 'watsons/Neu10.png', 'Ambalajda Türkçe "Hiyalüronik Konsantre Serum" yazıyor', '/neutrogena-hydro-boost-hyaluronik-konsantre-serum-15-ml/p/BP_1314985'),
 ('neutrogena', 'Neutrogena Ultra Sheer Yaşlanma Karşıtı SPF50 Yüz Güneş Kremi', 'teslim', 'watsons/Neu16.png', 'Ambalaj İngilizce/Fransızca ("Age Shield"); Watsons Türkiye\'de bu ambalajla satılıyor', '/neutrogena-ultra-sheer-yaslanma-karsiti-spf50-yuz-gunes-kremi-50-ml/p/BP_1492078'),
]
for sl in sorted(set(t[0] for t in T)):
    p = 'analiz/guncel/yeni_marka/%s/spec.py' % sl
    L = io.open(p, encoding='utf-8').read().split('\n')
    for s2, ad, dur, f, nt, sayfa in T:
        if s2 != sl:
            continue
        for i, l in enumerate(L):
            if l.startswith('    (%r, ' % ad):
                tur = re.match(r"\s*\(%s, '([^']+)'" % re.escape(repr(ad)), l).group(1)
                if dur == 'teslim':
                    L[i] = '    (%r, %r, \'teslim\', %r, %r, %r),' % (ad, tur, f, nt, {'kaynak': 'Watsons', 'sayfa': W + sayfa})
                else:
                    L[i] = '    (%r, %r, \'elendi\', \'\', %r),' % (ad, tur, nt)
                print(sl, dur, ad)
    io.open(p, 'w', encoding='utf-8').write('\n'.join(L))
