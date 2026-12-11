# -*- coding: utf-8 -*-
"""Bekleyen yeni ürünler için Trendyol ilan galerilerinden (sayfadaki "images" JSON'u, 4 ilan x 8 görsel) seçilen temiz
fotoğraflarla spec.py'lerdeki 'bekle' satırlarını teslime çevirir (26.10.2026). Görseller cdn.dsmcdn.com (Referer trendyol).

    python analiz/guncel/yeni_marka/_ty_bekle_teslim.py <tysec klasoru>
"""
import io, re, os, sys, shutil
KAY = sys.argv[1]
TY = 'https://www.trendyol.com'
T = [  # (dosya, spec klasoru, urun adi, ilan, kirp, not)
    ('Neu08_1_1.jpg', 'neutrogena', 'Neutrogena Hydro Boost Yorgunluk Karşıtı Göz Kremi', '/neutrogena/hydro-boost-yorgunluk-karsiti-goz-kremi-15-ml-p-2421885', '', 'Ambalajda Türkçe "Göz Kremi" yazıyor'),
    ('Neu09_0_3.jpg', 'neutrogena', 'Neutrogena Hydro Boost Konsantre Nemlendirici Krem', '/neutrogena/hydro-boost-konsantre-nemlendirici-krem-50-ml-yogun-yuz-kremi-p-755177481', '', 'Kavanozda Almanca "Aqua Intensivpflege" yazıyor; Türkiye\'de (Trendyol Neutrogena ilanı, Watsons) bu ambalajla satılıyor'),
    ('Neu19_1_1.jpg', 'neutrogena', 'Neutrogena Retinol Boost Yaşlanma Karşıtı Göz Kremi', '/neutrogena/retinol-boost-yaslanma-karsiti-goz-kremi-p-364062904', '', ''),
    ('Neu26_0_0.jpg', 'neutrogena', 'Neutrogena Canlandırıcı Günlük Peeling Jel (Pembe Greyfurt)', '/neutrogena/pembe-greyfurt-canlandirici-gunluk-peeling-jel-150-ml-p-743783770', 'orta+oto', 'SINIRDA: Visibly Clear serisi ("lekelenmeye eğilimli ciltler"). Yandaki şerit ve "150ml" etiketi kesildi'),
    ('Niv33_1_3.jpg', 'nivea', 'Nivea 55+ Kırışıklık Karşıtı + Yenileyici Yüz Kremi', '/nivea/kirisiklik-karsiti-yenileyici-krem-55-yas-50-ml-p-213221218', '0,650,815,1205', 'Yandaki şerit ve "UV filtresi" ikonu kesildi'),
    ('Ski24_0_1.jpg', 'skin401', 'Skin401 %2 Hyalüronik Asit + Peptit Yoğun Nemlendirici Serum', '/skin401/yenileyici-ve-yogun-nemlendirici-2-hyaluronik-asit-peptit-serum-30ml-p-772564985', 'oto', 'Üstteki "PETA approved" logosu kesildi'),
    ('Ski25_0_1.jpg', 'skin401', 'Skin401 %0,3 Retinol Yenileyici ve Sıkılaştırıcı Serum', '/skin401/0-3-retinol-gece-serumu-30-ml-kirisiklik-karsiti-cilt-yenileyici-ve-puruzsuzlestirici-p-788013946', 'oto', 'Üstteki "PETA approved" logosu kesildi'),
    ('The05_0_2.jpg', 'the-ceel', 'The Ceel Rice Milk Serum', '/the-ceel/pirinc-sutu-aydinlatici-ve-nemlendirici-leke-karsiti-cilt-tonu-esitleyici-yuz-serumu-30-ml-p-1156187957', '', ''),
    ('The13_0_0.jpg', 'the-ceel', 'The Ceel Tone Up Pink Sunscreen SPF50', '/the-ceel/leke-karsiti-ton-esitleyen-spf-50-pembe-renkli-gunes-kremi-glutatyon-hyaluronik-asit-50-ml-p-708727478', '250,0,862,1800', 'Fotoğraftaki yan şerit ve yazılar kesildi'),
    ('The14_0_0.jpg', 'the-ceel', 'The Ceel Skin Whitening Cream', '/the-ceel/cilt-beyazlatici-aydinlatici-leke-karsiti-krem-niacinamide-alpha-arbutin-tranexamic-acid-50-ml-p-708199579', '205,0,868,1800', 'Fotoğraftaki yan şerit ve yazılar kesildi'),
    ('The17_0_0.jpg', 'the-ceel', 'The Ceel Dark Spot Corrector Serum', '/the-ceel/leke-karsiti-ve-cilt-tonu-esitleyen-cilt-serumu-glutatyon-niacinamide-30-ml-p-714316345', 'orta', 'Fotoğraftaki yan şerit ve yazılar kesildi'),
    ('The20_0_0.jpg', 'the-ceel', 'The Ceel Collagen Hydro Bomb Mask', '/the-ceel/soyulabilen-kolajen-maske-glutatyon-ceramide-np-ve-yesil-cay-ozlu-50-ml-p-903258999', '280,0,860,1800', 'Soyulan maske. Fotoğraftaki yan şerit, yazılar ve hediye spatula kesildi'),
]
for sl in sorted(set(t[1] for t in T)):
    p = 'analiz/guncel/yeni_marka/%s/spec.py' % sl
    L = io.open(p, encoding='utf-8').read().split('\n')
    n = 0
    for f, s2, ad, ilan, kirp, nt in T:
        if s2 != sl:
            continue
        os.makedirs('analiz/guncel/yeni_marka/%s/ty2' % sl, exist_ok=True)
        shutil.copyfile(os.path.join(KAY, f), 'analiz/guncel/yeni_marka/%s/ty2/%s' % (sl, f))
        for i, l in enumerate(L):
            if l.startswith('    (%r, ' % ad) and "'bekle'" in l:
                tur = re.match(r"\s*\(%s, '([^']+)'" % re.escape(repr(ad)), l).group(1)
                ek = {'kaynak': 'Trendyol', 'sayfa': TY + ilan}
                if kirp:
                    ek['kirp'] = kirp
                L[i] = '    (%r, %r, \'teslim\', %r, %r, %r),' % (ad, tur, 'ty2/' + f, nt, ek)
                n += 1
    io.open(p, 'w', encoding='utf-8').write('\n'.join(L))
    print(sl, n)
