# -*- coding: utf-8 -*-
"""Bekleyen yeni ürünlerden Gemini ile formata çevrilenleri (analiz/83_gemini_isle.py çıktıları) spec.py'lerde teslime çevirir
(26.10.2026). Her biri orijinal fotoğrafla yan yana kontrol edildi, kullanıcı onayladı.

    python analiz/guncel/yeni_marka/_gemini_teslim.py
Sonra her marka için: 77_liste_yaz.py <spec> ve 74_yeni_teslim.py "<Marka>".
"""
import io, os, re, shutil
KOK = 'analiz/guncel/gemini/'
SL = {'Cla': 'clasy-care', 'Cre': 'cream-co', 'Niv': 'nivea', 'Sin': 'sinoz', 'The': 'the-ceel'}
# anahtar -> (spec'teki ürün adı, kaynak mağaza, ne yapıldı)
T = {
 'Cla06': ('Clasy Care Exfoliating AHA-BHA Peeling Serum', 'clasycare.com', 'Elde tutulmuş reklam görselinden şişe çıkarıldı; etiket metni satır satır verilerek yeniden üretildi'),
 'Cla08': ('Clasy Care Onarıcı Yüz Temizleme Jeli (Kuru ve Karma Ciltler)', 'clasycare.com', 'Sahneli (bitki önünde) görselden şeffaf şişe çıkarıldı'),
 'Cre07': ('Cream Co. Cica Balance Gel Moisturizer', 'Dermoeczanem', 'Kapağın üstündeki krem süsü kaldırıldı, kapak kapalı gösterildi'),
 'Niv32': ('Nivea 45+ Kırışıklık Karşıtı + Sıkılaştırıcı Yüz Kremi', 'Rossmann', '"Kaz ayağı" şeridi ve UV filtresi rozeti kaldırıldı'),
 'Niv34': ('Nivea Cellular Expert Filler Yoğun Yaşlanma Karşıtı Gündüz Kremi SPF30', 'Dermoeczanem', 'Arkadaki kutu kaldırıldı, yalnız kavanoz'),
 'Niv36': ('Nivea Cellular Expert Lift Bakuchiol Gündüz Kremi SPF30', 'Rossmann', 'Arkadaki kutu kaldırıldı, yalnız kavanoz'),
 'Niv37': ('Nivea Hyaluron Cellular Filler Göz ve Dudak Çevresi Kremi', 'Rossmann', 'Arkadaki kutu kaldırıldı, yalnız tüp'),
 'Niv18': ('Nivea Luminous630 Leke Karşıtı Serum', 'Gratis', 'Çerçeve, kutu ve reklam yazıları kaldırıldı; etiket metni satır satır verilerek yeniden üretildi'),
 'Sin20': ('Sinoz Avocado Bomb Revitalizing Eye Cream', 'Gratis', 'Alttaki reklam yazısı kaldırıldı; kavanoz açık, içindeki krem görünüyor (bütün kaynaklarda böyle)'),
 'The09': ('The Ceel Salmon DNA PDRN Cream', 'Gratis', 'Yandaki kutu kaldırıldı; kavanoz şeffaf kapağıyla gösterildi'),
}
for sl in sorted(set(SL.values())):
    p = 'analiz/guncel/yeni_marka/%s/spec.py' % sl
    L = io.open(p, encoding='utf-8').read().split('\n')
    deg = 0
    for k, (ad, mg, nt) in T.items():
        if SL[k[:3]] != sl: continue
        i = next((i for i, l in enumerate(L) if "'bekle'" in l and l.startswith('    (%r, ' % ad)), None)
        if i is None: print('SPECTE BEKLE YOK', k, ad); continue
        os.makedirs('analiz/guncel/yeni_marka/%s/gemini' % sl, exist_ok=True)
        shutil.copyfile(os.path.join(KOK, k + '.png'), 'analiz/guncel/yeni_marka/%s/gemini/%s.png' % (sl, k))
        tur = re.search(r", '([^']+)', 'bekle'", L[i]).group(1)
        not_ = nt + '. Kaynak görsel Gemini ile formata çevrildi (beyaz zemin); etiket orijinalle karşılaştırıldı'
        L[i] = '    (%r, %r, \'teslim\', %r, %r, %r),' % (ad, tur, 'gemini/%s.png' % k, not_, {'kaynak': mg + ' (Gemini ile formata çevrildi)'})
        deg += 1
    io.open(p, 'w', encoding='utf-8').write('\n'.join(L))
    print(sl, deg)
