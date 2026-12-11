# -*- coding: utf-8 -*-
"""Bekleyen yeni ürünler için mağaza site haritalarındaki (kaynak/guncel_2026-10-19 + eczane site haritaları) galeri
görsellerinden seçilen temiz fotoğraflarla spec.py'lerdeki 'bekle' satırlarını teslime çevirir (26.10.2026).
Dermoeczanem/Narecza (Ticimax) görselinde '-K' küçük, '-B' 800 px büyük boy. Kutu + ürün yan yana olanlarda yalnız ürün kesildi.

    python analiz/guncel/yeni_marka/_eczane_teslim.py <hr2_dosyalar.json>
"""
import io, re, os, sys, json, shutil
R = {(r[0], '%d_%d' % (r[1], r[2])): r for r in json.load(open(sys.argv[1], encoding='utf-8'))}
KAY = {'dermoeczanem': 'Dermoeczanem', 'narecza': 'Narecza', 'cosmetica': 'Cosmetica', 'Rossmann': 'Rossmann', 'Gratis': 'Gratis'}
KUTU = 'Kutu + ürün fotoğrafından yalnız ürün kesildi'
T = [  # (anahtar, gorsel, spec klasoru, urun adi, kirp, not)
    ('Bio07', '0_0', 'bioderma', 'Bioderma Sébium Mat Control', '', 'SINIRDA: Sébium (karma/yağlı cilt) serisi'),
    ('Bio08', '0_0', 'bioderma', 'Bioderma Sébium Lotion', '', 'SINIRDA: Sébium serisi, salisilik asitli tonik'),
    ('Bio09', '0_0', 'bioderma', 'Bioderma Photoderm Cover Touch SPF50+', '', 'Renkli güneş kremi; fotoğraftaki ton "very light"'),
    ('Cla01', '0_0', 'clasy-care', 'Clasy Care Face Up Skin Restorative Cream', '446,60,680,775', KUTU),
    ('Cla03', '0_0', 'clasy-care', 'Clasy Care Face Up Skin Under Eye Cream', '441,75,665,765', KUTU),
    ('Neu01', '1_0', 'neutrogena', 'Neutrogena Hydro Boost Water Gel Nemlendirici', 'orta+oto', 'Yeni cam kavanoz ambalajı; yandaki şerit ve "50ml" etiketi kesildi'),
    ('Neu09', '1_0', 'neutrogena', 'Neutrogena Hydro Boost Konsantre Nemlendirici Krem', '60,340,490,925', KUTU),
    ('Neu16', '0_0', 'neutrogena', 'Neutrogena Ultra Sheer Yaşlanma Karşıtı SPF50 Yüz Güneş Kremi', 'oto', 'Fotoğrafın altındaki renkli şerit kesildi'),
    ('Niv41', '0_0', 'nivea', 'Nivea Aqua Rose Nemlendirici Jel Krem', '130,380,640,1000', KUTU),
    ('Niv42', '0_0', 'nivea', 'Nivea Aqua Rose Organik Gül Suyu İçeren Yüz Yıkama Köpüğü', '', ''),
    ('Pur17', '0_0', 'pure-choice', 'Pure Choice SPF 50 Güneş Koruyucu Krem', '', ''),
    ('Pur18', '0_0', 'pure-choice', 'Pure Choice Yüz ve Vücut İçin Temizleme Yağı', '', ''),
    ('Ski27', '1_0', 'skin401', 'Skin401 Hydra Care Yoğun Nemlendirici Yüz ve Vücut Kremi', '440,15,660,785', KUTU),
    ('The09', '0_0', 'the-ceel', 'The Ceel Salmon DNA PDRN Cream', '5,270,475,720', KUTU),
    ('The21', '0_0', 'the-ceel', 'The Ceel Retinal Shot Tightening Booster', '230,5,458,1018', KUTU),
    ('The22', '1_0', 'the-ceel', 'The Ceel Hydra Pro Intense Moisturizing Cream', '100,5,496,1018', KUTU),
]
for sl in sorted(set(t[2] for t in T)):
    p = 'analiz/guncel/yeni_marka/%s/spec.py' % sl
    L = io.open(p, encoding='utf-8').read().split('\n')
    n = 0
    for k, ij, s2, ad, kirp, nt in T:
        if s2 != sl:
            continue
        r = R[(k, ij)]
        os.makedirs('analiz/guncel/yeni_marka/%s/ec' % sl, exist_ok=True)
        uz = '.png' if r[5].lower().endswith('.png') else ('.webp' if 'webp' in r[5] else '.jpg')
        hedef = 'ec/%s_%s%s' % (k, ij, uz)
        shutil.copyfile(r[6], 'analiz/guncel/yeni_marka/%s/%s' % (sl, hedef))
        raf = re.sub(r'-p-\w+$', '', r[4].rstrip('/').split('/')[-1]).replace('-', ' ')
        for i, l in enumerate(L):
            if l.startswith('    (%r, ' % ad) and "'bekle'" in l:
                tur = re.match(r"\s*\(%s, '([^']+)'" % re.escape(repr(ad)), l).group(1)
                ek = {'kaynak': KAY.get(r[3], r[3]), 'sayfa': r[4]}
                ek = {a: b for a, b in ek.items() if b}
                if kirp:
                    ek['kirp'] = kirp
                L[i] = '    (%r, %r, \'teslim\', %r, %r, %r),' % (ad, tur, hedef, nt, ek)
                n += 1
    io.open(p, 'w', encoding='utf-8').write('\n'.join(L))
    print(sl, n)
