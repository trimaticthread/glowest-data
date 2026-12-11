# -*- coding: utf-8 -*-
"""Hepsiburada galerilerinden (productimages.hepsiburada.net/s/<n>/1500/<id>.jpg) bulunan temiz fotoğraflarla
spec.py'lerdeki 'bekle' satırlarını teslime çevirir (26.10.2026). Galeriler Brave'de HB arama + ürün sayfalarından toplandı."""
import io, re
HB = 'https://www.hepsiburada.com'
T = {  # (spec klasoru, urun adi) -> (dosya, raftaki ad, sayfa, kirp, not)
 ('neutrogena', 'Neutrogena Hydro Boost Gel Cream Nemlendirici (Kuru Ciltler)'):
    ('hb/Neu02_1_3.jpg', 'Neutrogena Hydro Boost Gel Cream Kuru Ciltler İçin Nemlendirici 50 ml', '/neutrogena-hydro-boost-gel-cream-kuru-ciltler-icin-nemlendirici-50-ml-pm-HBC00005XK3HI', '', 'Ambalajda Türkçe "Jel Krem" yazıyor'),
 ('neutrogena', 'Neutrogena Retinol Boost Yaşlanma Karşıtı Gündüz Kremi SPF15'):
    ('hb/Neu18_1_3.jpg', 'Neutrogena Retinol Boost Gündüz Kremi SPF15 50 ml', '/neutrogena-retinol-boost-gunduz-kremi-antiaging-50-ml-neutrogena-retinol-boost-gece-kremi-antiaging-50-ml-pm-HBC00002WJE6V', '330,220,749,1280', 'Gündüz + gece kremi fotoğrafından yalnız gündüz kremi kesildi. Rossmann\'da şu an stokta yok; Google AI Modu: satışta'),
 ('neutrogena', 'Neutrogena Skin Detox Arındırıcı Kil Maskesi'):
    ('hb/Neu21_0_1.jpg', 'Neutrogena Skin Detox Arındırıcı Kil Maskesi 150 ml', '/neutrogena-skin-detox-arindirici-kil-maskesi-150-ml-pm-HB00000IGM48', '', 'Fotoğraf orta çözünürlükte (ürün ~570 px), yazılar okunuyor'),
 ('neutrogena', 'Neutrogena Canlandırıcı Yüz Temizleme Jeli (Pembe Greyfurt)'):
    ('hb/Neu25_0_1.jpg', 'Neutrogena Canlandırıcı Yüz Temizleme Jeli 200 ml', '/neutrogena-canlandirici-yuz-temizleme-jeli-200-ml-pm-HBC0000AHGJXL', '', 'SINIRDA: %0,5 salisilik asit, "lekelenmeye yatkın ciltler için" (Visibly Clear serisi). Yeni formül ambalajı'),
 ('skin401', 'Skin401 %10 Azelaik Asit Yoğun Bakım Jel Serum'):
    ('hb/Ski23_0_0.jpg', 'SKIN401 Pro %10 Azelaik Asit Yoğun Bakım Jel Serum 30 ml', '/skin401-pro-10-azelaik-asit-yogun-bakim-jel-serum-30-ml-pm-HBC0000IYCKW2', 'oto', 'SINIRDA: azelaik asit. Üstteki "PETA approved" logosu kesildi'),
 ('skin401', 'Skin401 SPF 50+ Leke Görünümü Karşıtı Güneş Kremi'):
    ('hb/Ski29_0_2.jpg', 'SKIN401 Aloe Vera Nemlendiricili Leke Karşıtı Güneş Kremi SPF 50+ 50 ml', '/skin401-spf-50-leke-karsiti-aloe-vera-nemlendiricili-gunes-kremi-50-ml-pm-HBC00004G5CQF', 'oto', 'Üstteki "PETA approved" logosu kesildi'),
 ('skin401', 'Skin401 SPF 50+ Hydra-Fresh Nemlendirici Güneş Kremi'):
    ('hb/Ski30_1_1.jpg', 'SKIN401 SPF50+ Hydra-Fresh Sunscreen Nemlendirici & Tazeleyici Güneş Kremi 50 ml', '/skin401-spf50-hydra-fresh-sunscreen-nemlendirici-tazeleyici-gunes-kremi-50-ml-pm-HBC0000KIO9VN', 'oto', 'Üstteki "PETA approved" logosu kesildi'),
 ('skin401', 'Skin401 SPF 50+ Mineral Filtreli Güneş Kremi'):
    ('hb/Ski31_0_0.jpg', 'SKIN401 Mineral Filtreli Güneş Kremi SPF 50+ 50 ml', '/skin401-renk-esitleyici-ve-mineral-filtreli-gunes-kremi-seti-pm-HBC00006DP3V4', '796,150,1460,1500', 'İkili set fotoğrafından yalnız mineral filtreli olan kesildi'),
 ('skin401', 'Skin401 SPF 50+ Pink Tone-Up Pembe Ton Eşitleyici Güneş Kremi'):
    ('hb/Ski31_0_0.jpg', 'SKIN401 Pink Tone-Up Renk Eşitleyici Güneş Kremi SPF 50+ 50 ml', '/skin401-renk-esitleyici-ve-mineral-filtreli-gunes-kremi-seti-pm-HBC00006DP3V4', '40,150,712,1500', 'İkili set fotoğrafından yalnız pembe ton eşitleyici olan kesildi'),
 ('the-ceel', 'The Ceel Salmon DNA PDRN Serum'):
    ('hb/The08_0_0.jpg', 'The Ceel Somon DNA PDRN Yüz Serumu 30 ml', '/the-ceel-somon-dna-pdrn-yuz-serumu-pm-HBC0000CWHNEO', 'orta', 'Fotoğraftaki yan şerit ve yazılar kesildi'),
 ('the-ceel', 'The Ceel Retinol Serum'):
    ('hb/The18_1_1.jpg', 'The Ceel Retinol Yüz Serumu 30 ml', '/the-ceel-retinol-yuz-serumu-30-ml-a-vitamini-ve-hyaluronik-asit-pm-HBC0000L62D5H', 'orta', 'Fotoğraftaki yan şerit ve yazılar kesildi'),
}
for sl in sorted(set(k[0] for k in T)):
    p = 'analiz/guncel/yeni_marka/%s/spec.py' % sl
    L = io.open(p, encoding='utf-8').read().split('\n')
    n = 0
    for i, l in enumerate(L):
        for (s2, ad), (f, raf, sayfa, kirp, nt) in T.items():
            if s2 == sl and l.startswith('    (%r, ' % ad) and "'bekle'" in l:
                tur = re.match(r"\s*\(%s, '([^']+)'" % re.escape(repr(ad)), l).group(1)
                ek = {'kaynak': 'Hepsiburada', 'raf': raf, 'sayfa': HB + sayfa}
                if kirp:
                    ek['kirp'] = kirp
                L[i] = '    (%r, %r, \'teslim\', %r, %r, %r),' % (ad, tur, f, nt, ek)
                n += 1
    io.open(p, 'w', encoding='utf-8').write('\n'.join(L))
    print(sl, n)
