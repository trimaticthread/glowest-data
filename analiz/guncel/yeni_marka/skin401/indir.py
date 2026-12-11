# -*- coding: utf-8 -*-
# Skin401 resmi Shopify sitesinden (skin401.com, 26.10.2026) ürün başına ilk iki görsel.
import io, json, urllib.request
from PIL import Image, ImageDraw, ImageFont
P = 'https://cdn.shopify.com/s/files/1/0681/6360/0583/files/'
L = {
 0: ('%10 Azelaik Asit Yoğun Bakım Jel Serum', 'azelaic2.png', 'Azelaic_5-_10.png'),
 1: ('Cica Yatıştırıcı ve Ton Eşitleyici Tonik Pad', 'toner-1.jpg', 'toner-2.jpg'),
 2: ('Hyalüronik Asit + Seramid Göz Çevresi Kremi', 'eyecream-rev_ze_1_681ca780-856f-4196-ba9a-1b3bddc61f77.png', ''),
 3: ('Hydra Care Yüz ve Vücut Kremi', 'hydracream_968e02ca-3d4d-4554-be8b-f4e0d2f43a3d.jpg', ''),
 6: ('Meyve Enzimli Jel Maske', 'skin401-bright-smooth-fruit-enzyme-mask-100ml-8684221140404-1340591.jpg', 'skin401-bright-smooth-fruit-enzyme-mask-100ml-8684221140404-9933997.jpg'),
 7: ('Nazik Nemlendirici Yüz Temizleme Jeli', 'skin401-gentle-moist-cleansing-gel-200-ml-8684221140053-379320.jpg', 'skin401-gentle-moist-cleansing-gel-200-ml-8684221140053-770741.jpg'),
 8: ('%2 Salisilik Asit BHA Tonik', 'skin401-2-salicylic-acid-bha-clarify-toner-200-ml-8684221140022-240242.jpg', 'skin401-2-salicylic-acid-bha-clarify-toner-200-ml-8684221140022-237032.jpg'),
 9: ('%5 Glikolik Asit AHA Tonik', 'skin401-5-glycolic-acid-aha-relief-toner-200-ml-8684221140039-753020.jpg', 'skin401-5-glycolic-acid-aha-relief-toner-200-ml-8684221140039-605678.jpg'),
 10: ('BHA Arındırıcı Yüz Temizleme Jeli', 'skin401-bha-purify-cleansing-gel-200-ml-8684221140046-428135.jpg', 'skin401-bha-purify-cleansing-gel-200-ml-8684221140046-489369.jpg'),
 11: ('%2 Alfa Arbutin Serum', 'skin401-2-alpha-arbutin-equalizer-serum-30-ml-8684221140121-931781.jpg', 'skin401-2-alpha-arbutin-equalizer-serum-30-ml-8684221140121-943619.jpg'),
 12: ('%10 Niasinamid Serum', 'skin401-10-niacinamide-refresh-bright-serum-30-ml-8684221140107-306757.jpg', 'skin401-10-niacinamide-refresh-bright-serum-30-ml-8684221140107-725218.jpg'),
 13: ('%10 C Vitamini Serum', 'skin401-10-pure-vitamin-c-serum-30-ml-8684221140114-352993.jpg', 'skin401-10-pure-vitamin-c-serum-30-ml-8684221140114-813332.jpg'),
 14: ('%10 AHA + %2 BHA Peeling Serum', 'skin401-10-aha-2-bha-peeling-serum-30-ml-8684221140015-673948.jpg', 'skin401-10-aha-2-bha-peeling-serum-30-ml-8684221140015-583246.jpg'),
 15: ('Bakuchiol + Multipeptit Krem', 'skin401-multipeptide-bakuchiol-anti-age-cream-50-ml-8684221140077-871173.jpg', 'skin401-multipeptide-bakuchiol-anti-age-cream-50-ml-8684221140077-463087.jpg'),
 16: ('Niasinamid Krem', 'skin401-niacinamide-refreshing-cream-50-ml-8684221140084-310841.jpg', 'skin401-niacinamide-refreshing-cream-50-ml-8684221140084-894096.jpg'),
 17: ('%5 Kafein Göz Serumu', 'skin401-5-caffein-easy-depuffing-serum-30-ml-8684221140138-455497.jpg', 'skin401-5-caffein-easy-depuffing-serum-30-ml-8684221140138-119172.jpg'),
 18: ('Cica Centella Krem', 'skin401-calm-repair-cica-cream-50-ml-8684221140091-918600.jpg', 'skin401-calm-repair-cica-cream-50-ml-8684221140091-914592.jpg'),
 19: ('Yoğun Nemlendirici Krem', 'skin401-intensive-moisturising-cream-50-ml-8684221140060-741386.jpg', 'skin401-intensive-moisturising-cream-50-ml-8684221140060-493980.jpg'),
 20: ('SPF 50+ Leke Karşıtı Güneş Kremi', 'sari.jpg', 'skin401-blemish-control-spf50-sunscreen-50-ml-8684221140145-150398.jpg'),
 21: ('Kalendula Temizleme Yağı', 'skin401-calendula-pure-fresh-cleansing-oil-200-ml-8684221140169-467279.jpg', 'skin401-calendula-pure-fresh-cleansing-oil-200-ml-8684221140169-947134.jpg'),
 22: ('%2 Hyalüronik Asit + Peptit Serum', 'skin401-renewal-2-hyaluronic-acid-peptide-serum-8684221140152-947701.jpg', 'skin401-renewal-2-hyaluronic-acid-peptide-serum-8684221140152-616370_13f805a0-582b-46b4-af44-ca071bfe7ed6.jpg'),
 23: ('%0,3 Retinol Serum', 'skin401-03-retinol-firm-renew-serum-30-ml-8684221140206-531208.jpg', 'skin401-03-retinol-firm-renew-serum-30-ml-8684221140206-522566_ef8a9118-4fbe-4173-98ab-833ca8f9e5f0.jpg'),
 24: ('%5 Azelaik Asit Serum', 'skin401-5-azelaic-acid-sooth-blemish-relief-serum-30-ml-8684221140190-699088_399255a7-86bc-4d03-9831-6b619872fc55.jpg', 'skin401-5-azelaic-acid-sooth-blemish-relief-serum-30-ml-8684221140190-829155.jpg'),
 25: ('SPF 50+ Hydra-Fresh Güneş Kremi', 'mavi.jpg', 'skin401-spf50-hydra-fresh-sunscreen-nemlendirici-tazeleyici-gunes-kremi-50-ml-8684221140213-957076.jpg'),
 26: ('SPF 50+ Mineral Filtreli Güneş Kremi', 'yesil.jpg', 'skin401-spf-50-mineral-filter-sunscreen-mineral-filtre-gunes-kremi-50-ml-8684221140237-415676.jpg'),
 27: ('SPF 50+ Pink Tone-Up Güneş Kremi', 'pembe.jpg', 'skin401-spf50-pink-tone-up-sunscreen-pembe-ton-esitleyici-gunes-kremi-50-ml-8684221140220-813924_890ae70b-2a45-499b-b6ea-677ec553ac7c.jpg'),
 29: ('Traneksamik Asit + Retinol Göz Kremi', 'skin401-tranexamic-acid-retinol-eye-contour-cream-20ml-8684221140312-871040_eedb9c70-86d5-4c1e-b6ae-786108dd5a31.jpg', 'skin401-tranexamic-acid-retinol-eye-contour-cream-20ml-8684221140312-191473.jpg'),
 31: ('Salisilik Asit + Kömür Kil Maskesi', 'skin401-purifying-salicylic-charchoal-mask-75ml-8684221140329-934055.jpg', 'skin401-purifying-salicylic-charchoal-mask-75ml-8684221140329-682874_35eac0f3-fdc6-4a48-8497-f97167e77293.jpg'),
 34: ('Rice Glow Pirinç Özlü Tonik', 'skin401-pirinc-ozlu-aydinlatici-dengeleyici-tonik-200ml-8684221140374-882134.png', 'skin401-pirinc-ozlu-aydinlatici-dengeleyici-tonik-200ml-8684221140374-448702.png'),
 35: ('Pirinç Özlü Yüz Temizleme Jeli', 'skin401-pirinc-ozlu-aydinlatici-yuz-temizleme-jeli-200ml-8684221140367-738097_8ab183d2-60c8-41d4-ac85-907431ecc26a.png', 'skin401-pirinc-ozlu-aydinlatici-yuz-temizleme-jeli-200ml-8684221140367-632178.png'),
 36: ('Rice Glow Pirinç Özlü Serum', 'skin401-pirinc-ozlu-aydinlatici-ve-parlaklik-etkili-serum-30ml-8684221140381-687628.png', 'skin401-pirinc-ozlu-aydinlatici-ve-parlaklik-etkili-serum-30ml-8684221140381-907837.png'),
 37: ('Pirinç Özlü Besleyici Krem', 'skin401-pirinc-ozlu-besleyici-nemlendirici-ipeksi-krem-50ml-8684221140398-535840.png', 'skin401-pirinc-ozlu-besleyici-nemlendirici-ipeksi-krem-50ml-8684221140398-139004.png'),
}
out = []
for k, (ad, *ims) in L.items():
    for j, im in enumerate(ims):
        if not im:
            continue
        f = 'analiz/guncel/yeni_marka/skin401/resmi/%02d_%d.jpg' % (k, j)
        try:
            b = urllib.request.urlopen(urllib.request.Request(P + im + '?width=1600', headers={'User-Agent': 'Mozilla/5.0'}), timeout=40).read()
            I = Image.open(io.BytesIO(b)).convert('RGB')
            I.save(f, quality=95)
            out.append(('%02d_%d' % (k, j), ad, I.size))
        except Exception as e:
            print('ERR', k, j, e)
json.dump(out, open('analiz/guncel/yeni_marka/skin401/resmi/_liste.json', 'w', encoding='utf-8'), ensure_ascii=False)
fn = ImageFont.truetype('segoeui.ttf', 11)
S, H = 8, 165
t = Image.new('RGB', (S * H, -(-len(out) // S) * (H + 28)), (160, 160, 160))
c = ImageDraw.Draw(t)
for i, (n, ad, sz) in enumerate(out):
    I = Image.open('analiz/guncel/yeni_marka/skin401/resmi/%s.jpg' % n)
    I.thumbnail((H - 4, H - 4))
    X, Y = (i % S) * H, (i // S) * (H + 28)
    t.paste(I, (X + 2, Y + 2))
    c.text((X + 3, Y + H - 2), '%s %dx%d' % (n, sz[0], sz[1]), fill=(130, 0, 0), font=fn)
    c.text((X + 3, Y + H + 11), ad[:30], fill=(0, 0, 0), font=fn)
t.save('analiz/guncel/yeni_marka/skin401/_resmi.jpg')
print(len(out))
