# -*- coding: utf-8 -*-
"""Bekleyen ürünler: 80_rembg_isle.py çıktıları (BiRefNet / SAM / gölge temizliği, gerekirse Real-ESRGAN büyütme) elle tek tek
kontrol edildikten sonra spec.py'lerde teslime çevrilir; uymayanların nedeni yazılır (26.10.2026).

    python analiz/guncel/yeni_marka/_rembg_teslim.py
Çıktı klasörleri: analiz/guncel/rembg_deneme/toplu (1. tur), toplu2 (dikdörtgen istemle tekrar).
"""
import io, os, re, shutil
KOK = 'analiz/guncel/rembg_deneme/'
SL = {'Cla': 'clasy-care', 'Cre': 'cream-co', 'Mam': 'mamonde', 'Mar': 'mary-may', 'Neu': 'neutrogena', 'Niv': 'nivea',
      'Sin': 'sinoz', 'Ski': 'skin401', 'The': 'the-ceel', 'Dr.': 'dr-althea'}
YON = {'birefnet': 'arka plan ve süs yapay zekâyla (BiRefNet) temizlendi', 'sam': 'arkasındaki kutu yapay zekâyla (SAM) ayrıldı',
       'golge': 'sert siyah gölge ve süs yapay zekâyla (BiRefNet) temizlendi'}
# anahtar -> (spec'teki ürün adı, kaynak mağaza, yöntem, klasör, ek not)
T = {
 'Cla04': ('Clasy Care Restorative Serum', 'clasycare.com', 'birefnet', 'toplu', 'Pembe zemin beyazlatıldı; kaynak küçük olduğu için Real-ESRGAN ile 2x büyütüldü'),
 'Cla05': ('Clasy Care Radiant Eye Contour Serum', 'clasycare.com', 'birefnet', 'toplu', 'Yeşil zemin beyazlatıldı; kaynak küçük olduğu için Real-ESRGAN ile 2x büyütüldü'),
 'Cla11': ('Clasy Care Ölü Deriye Karşı Kil Maskesi', 'clasycare.com', 'sam', 'toplu', 'Reklam görselindeki tüp ayrıldı'),
 'Cre01': ('Cream Co. PDRN Collagen Renew Moisturizer', 'Dermoeczanem', 'golge', 'toplu', ''),
 'Cre02': ('Cream Co. SOS Capsule Cream', 'Dermoeczanem', 'golge', 'toplu', 'Alttaki "çift fazlı SOS kapsül krem" yazısı da kaldırıldı'),
 'Cre04': ('Cream Co. Everyday Pink SPF', 'Dermoeczanem', 'golge', 'toplu', ''),
 'Cre05': ('Cream Co. Everyday CC SPF', 'Dermoeczanem', 'golge', 'toplu', 'Renkli (yeşilden ten rengine dönen) güneş kremi'),
 'Cre06': ('Cream Co. Peptide Glow Face Mist', 'Dermoeczanem', 'golge', 'toplu', ''),
 'Mam09': ('Mamonde Flora Glow Rose Ball Mask', 'Korendy', 'birefnet', 'toplu', 'Tek kullanımlık 3,5 ml poşet (ürünün kendi ambalajı)'),
 'Mar29': ('Mary&May Spicule Collagen PDRN Cream', 'Gratis', 'birefnet', 'toplu', 'Tüpün yanındaki krem lekesi kaldırıldı'),
 'Mar30': ('Mary&May Spicule Azelaic PDRN Cream', 'Korendy', 'birefnet', 'toplu', 'Tüpün yanındaki krem lekesi kaldırıldı'),
 'Neu11': ('Neutrogena Collagen Bank Nemlendirici Gece Kremi', 'Gratis', 'sam', 'toplu', ''),
 'Neu12': ('Neutrogena Collagen Bank SPF30 Nemlendirici Gündüz Kremi', 'Rossmann', 'sam', 'toplu', ''),
 'Neu13': ('Neutrogena Collagen Bank Canlandırıcı Jel Göz Kremi', 'Rossmann', 'sam', 'toplu', ''),
 'Niv20': ('Nivea Luminous630 Leke Karşıtı Gece Kremi', 'Rossmann', 'sam', 'toplu', ''),
 'Niv21': ('Nivea Luminous630 Leke Karşıtı Güneş Koruyucu Yüz Kremi SPF50', 'Dermoeczanem', 'sam', 'toplu', ''),
 'Niv22': ('Nivea Luminous630 Koyu Halka Karşıtı Göz Bakım Kremi', 'Trendyol', 'sam', 'toplu', ''),
 'Niv23': ('Nivea Q10 Power Kırışıklık Karşıtı Gündüz Kremi', 'Gratis', 'sam', 'toplu', ''),
 'Niv25': ('Nivea Q10 Power Kırışıklık Karşıtı Göz Bakım Kremi', 'Gratis', 'sam', 'toplu', ''),
 'Niv26': ('Nivea Q10 Energy C Vitamini Gündüz Kremi SPF15', 'Gratis', 'sam', 'toplu', 'Kaynak çerçeveli reklam görseli; ürün küçük olduğu için Real-ESRGAN ile büyütüldü'),
 'Niv27': ('Nivea Q10 Energy C Vitamini Gece Kremi', 'Gratis', 'sam', 'toplu', ''),
 'Niv28': ('Nivea Q10 Energy C Vitamini Canlandırıcı Göz Kremi', 'Gratis', 'sam', 'toplu', ''),
 'Niv31': ('Nivea Q10 Kırışıklık Karşıtı Çift Etkili Serum', 'Gratis', 'birefnet', 'toplu', ''),
 'Niv35': ('Nivea Cellular Expert Filler Dolgunlaştırıcı Serum', 'Dermoeczanem', 'sam', 'toplu', ''),
 'Sin21': ('Sinoz Avocado Bomb Moisturizing Face Cream', 'Gratis', 'birefnet', 'toplu', '"Kuru ciltler için" rozeti ve alttaki yazı kaldırıldı'),
 'The15': ('The Ceel Facial Toner (Gözenek Sıkılaştırıcı & Arındırıcı)', 'Gratis', 'sam', 'toplu', ''),
 'Cla07': ('Clasy Care Leke Karşıtı Niasinamid ve Hyaluronik Asit Tonik', 'clasycare.com', 'sam', 'toplu2', 'Sahneli (banyo tezgâhı) görselden şişe ayrıldı'),
 'Cre03': ('Cream Co. Everyday SPF', 'Dermoeczanem', 'golge', 'toplu2', ''),
 'Niv24': ('Nivea Q10 Power Kırışıklık Karşıtı Gece Kremi', 'Dermoeczanem', 'sam', 'toplu2', ''),
 'Niv29': ('Nivea Q10 Ekstra Besleyici Gündüz Kremi SPF15 (Argan Yağı)', 'Rossmann', 'sam', 'toplu2', ''),
 'Niv30': ('Nivea Q10 Ekstra Besleyici Gece Kremi (Argan Yağı)', 'Rossmann', 'sam', 'toplu2', ''),
 'Niv43': ('Nivea Sun Nemlendirici Primer Serum SPF50', 'Rossmann', 'sam', 'toplu2', ''),
 'The16': ('The Ceel Intense Repair & Moisturizer Cica Cream', 'Gratis', 'sam', 'toplu2', ''),
}
# denenip uymayanlar: (ürün adı, neden)
RED = {
 'Cla12': ('Clasy Care Aloe Vera Gel Mask', 'Bütün görsellerde ürünün üstünde reklam yazısı var; yapay zekâyla temizlemede de yazı ürünle birleşiyor'),
 'Cre07': ('Cream Co. Cica Balance Gel Moisturizer', 'Kapağın üstünde krem süsü var, ürünle birleşik; yapay zekâyla ayrılamadı'),
 'Sin20': ('Sinoz Avocado Bomb Revitalizing Eye Cream', 'Bütün görsellerde kavanoz açık, üstünde krem (süslü); yapay zekâyla ayrılamaz'),
 'The09': ('The Ceel Salmon DNA PDRN Cream', 'Bütün görsellerde kavanoz kapaksız, üstünde krem (süslü); yapay zekâyla ayrılamaz'),
 'Niv39': ('Nivea Cellular Epigenetics Yaşlanma Karşıtı Gündüz Kremi SPF30', 'Türkiye mağazalarında bu ürünün hiçbir görseli bulunamadı'),
 'Cla06': ('Clasy Care Exfoliating AHA-BHA Peeling Serum', 'Bütün görseller elde tutulmuş ya da sahneli; yapay zekâ şişenin yalnız etiketini ayırabildi'),
 'Cla08': ('Clasy Care Onarıcı Yüz Temizleme Jeli (Kuru ve Karma Ciltler)', 'Tek görsel sahneli (bitki önünde şeffaf şişe); yapay zekâ şeffaf şişeyi bütün ayıramadı'),
 'Niv32': ('Nivea 45+ Kırışıklık Karşıtı + Sıkılaştırıcı Yüz Kremi', 'Kavanoz her görselde kutu/şerit önünde; yapay zekâyla ayırmada kavanoz eksik kaldı'),
 'Niv34': ('Nivea Cellular Expert Filler Yoğun Yaşlanma Karşıtı Gündüz Kremi SPF30', 'Kavanoz her görselde kutunun önünde; yapay zekâ yalnız kapağı ayırabildi'),
 'Niv36': ('Nivea Cellular Expert Lift Bakuchiol Gündüz Kremi SPF30', 'Kavanoz kutunun önünde; yapay zekâyla ayırmada NIVEA logosu delik kaldı'),
 'Niv37': ('Nivea Hyaluron Cellular Filler Göz ve Dudak Çevresi Kremi', 'Tüp kutunun önünde, aynı renkte; yapay zekâyla ayrılamadı'),
 'Niv38': ('Nivea Cellular Epigenetics Yaşlanma Karşıtı Gece Kremi', 'Tek görsel çerçeveli reklam (üstünde damga); yapay zekâyla ayrılamadı'),
 'Niv40': ('Nivea Cellular Epigenetics Göz Serumu', 'Tek görsel çerçeveli reklam, şeffaf şişenin üstünde damga; yapay zekâyla ayrılamadı'),
 'Ski26': ('Skin401 Hyalüronik Asit + Seramid Yoğun Nemlendirici Göz Çevresi Kremi', 'Kavanoz görselde çok küçük ve kutunun önünde; yapay zekâ yalnız kapağı ayırabildi'),
 'Ski28': ('Skin401 Meyve Enzimli Aydınlatıcı ve Pürüzsüzleştirici Jel Maske', 'Kavanoz kutunun önünde; yapay zekâyla ayırmada etiket kenarları bozuldu'),
 'The19': ('The Ceel Eye Contour Cream', 'Tüp kutunun önünde, aynı gri tonda; yapay zekâyla ayrılamadı'),
 'Niv18': ('Nivea Luminous630 Leke Karşıtı Serum', 'Şişe her görselde kutu önünde/çerçeveli; yapay zekâyla ayırmada kapak bozuk, yanında kutu izi kaldı'),
 'Niv19': ('Nivea Luminous630 Leke Karşıtı Gündüz Kremi', 'Şişe kutunun önünde; yapay zekâyla ayırmada şeffaf kapak bozuk kaldı'),
}
ELENEN = {
 'Dr.14': ('Dr. Althea Jelly Seal Dewy Mask', 'Kapsam dışı: tek kullanımlık jel kağıt maske (28 g x 4; Şeyma kuralı)'),
 'Dr.15': ('Dr. Althea Vita Glow Mask', 'Kapsam dışı: tek kullanımlık kağıt maske (28 g x 4; Şeyma kuralı)'),
}
for sl in sorted(set(SL.values())):
    p = 'analiz/guncel/yeni_marka/%s/spec.py' % sl
    L = io.open(p, encoding='utf-8').read().split('\n')
    deg = 0
    def bul(ad):
        b = next((ad[len(o):] for o in ('Mary&May ', 'Dr. Althea ') if ad.startswith(o)), None)   # spec'te B + '...'
        for i, l in enumerate(L):
            if "'bekle'" in l and (l.startswith('    (%r, ' % ad) or (b and l.startswith("    (B + %r, " % b))):
                return i
        return None
    for k, (ad, mg, yon, kl, nt) in T.items():
        if SL[k[:3]] != sl: continue
        f = os.path.join(KOK, kl, k + '.png')
        if not os.path.exists(f): print('YOK', k); continue
        os.makedirs('analiz/guncel/yeni_marka/%s/rembg' % sl, exist_ok=True)
        shutil.copyfile(f, 'analiz/guncel/yeni_marka/%s/rembg/%s.png' % (sl, k))
        i = bul(ad)
        if i is None: print('SPECTE YOK', k, ad); continue
        tur = re.search(r", '([^']+)', 'bekle'", L[i]).group(1)
        not_ = (nt + '. ' if nt else '') + 'Kaynak görselde %s (beyaz zemin, kare)' % YON[yon]
        L[i] = '    (%r, %r, \'teslim\', %r, %r, %r),' % (ad, tur, 'rembg/%s.png' % k, not_, {'kaynak': mg + ' (yapay zekâyla temizlendi)'})
        deg += 1
    for d, durum in ((RED, 'bekle'), (ELENEN, 'elendi')):
        for k, (ad, neden) in d.items():
            if SL[k[:3]] != sl: continue
            i = bul(ad)
            if i is None: print('SPECTE YOK', k, ad); continue
            tur = re.search(r", '([^']+)', 'bekle'", L[i]).group(1)
            L[i] = '    (%r, %r, %r, \'\', %r),' % (ad, tur, durum, neden)
            deg += 1
    io.open(p, 'w', encoding='utf-8').write('\n'.join(L))
    print(sl, deg)
