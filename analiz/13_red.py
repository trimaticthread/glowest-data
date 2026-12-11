# -*- coding: utf-8 -*-
"""Gozle bakilip reddedilen eslesmeler.

36 kontrol sayfasinin tamami tek tek incelendi (7 Eylul 2026). Asagidaki liste
o incelemede fotografi urune AIT OLMADIGI gorulen urunlerin adlari.

Sayfa numarasina degil URUN ADINA gore tutuluyor: eslestirici yeniden
calisinca sayfa duzeni degisebilir, ad degismez.

    python analiz/13_red.py            1. tur redlerini isle
    python analiz/13_red.py --vazgec   2. turda da yanlis cikanlari kapat

Cikti
    analiz/red_listesi.json    urun_id -> reddedilen fotograf adresleri
    analiz/vazgecilenler.json  iki tur de yanlis cikan urunler (aday aranmaz)
"""
import sys, json, io, csv

# 1. TUR: ilk adayi yanlis cikan urunler
RED_ADLARI = [
    # --- Avene ---
    'DermAbsolu Recontouring Serum', 'Pediatrics Lotion SPF50+',
    # --- Clinique ---
    'Clinique Acne Solutions Cleansing Foam',
    'Clinique All About Clean 2-in-1 Cleansing + Exfoliating Jelly',
    'Clinique Dramatically Different Hydrating Jelly',
    'Clinique Extra Mild Facial Bar', 'Clinique For Men Face Scrub',
    'Clinique Acne Solutions Cleansing Gel',
    'Clinique All About Clean Micellar Milk (Dry Skin)',
    'Clinique All About Clean Micellar Milk (Oily Combination Skin)',
    'Clinique All About Eyes Rich', 'Clinique All About Eyes Rich (old formula)',
    'Clinique Moisture Surge Hydrating Lotion',
    'Clinique Repairwear Anti-Gravity Eye Cream',
    'Clinique Take The Day Off Cleansing Balm',
    'Clinique Take The Day Off Cleansing Oil',
    'Clinique Take The Day Off Cleansing Oil (Discontinued)',
    'Clinique All About Clean Facial Foaming Soap', 'Clinique Clarifying Lotion 4',
    'Clinique Dramatically Different Hydrating Jelly Moisturizer',
    'Clinique Even Better Brightening Essence Lotion',
    'Clinique For Men Moisturizing Lotion',
    'Clinique Limited Edition Moisture Surge 100H Auto-Replenishing Hydrator',
    'Clinique Smart Treatment Oil', 'Clinique Spf 50 Sunscreen Face Cream',
    'Clinique Super Rescue Antioxidant Night Moisturizer, For Very Dry To Dry Skin',
    # --- Estee Lauder ---
    'Revitalizing Supreme+ Global Anti-Aging Cell Power Eye Balm',
    # --- Garnier ---
    'Garnier BHA+ Niacinamide Sheet Mask',
    'Garnier Vitamin C Night Cream (yoghurt Sleeping Mask)',
    'Garnier Hyaluron Barrier Repair Water Gel',
    'Garnier Micellar Vitamin C Cleansing Water', 'Garnier Salicylic Cleanser',
    'Garnier Super UV Hyaluronic Acid SPF50+ Protection Fluid',
    'Garnier Vitamin C + Serum Face Wash',
    # --- Heliocare / Janssen / Murad / Procsin ---
    'Heliocare Advanced Cream SPF 50',
    'Janssen Cosmetics Hyaluron Fluid', 'Janssen Cosmetics Purifying Mask',
    'Janssen Cosmetics Skin Contour Cream', 'Murad Firming Treatment Mask',
    'Yogun Nemlendirici Hyaluronik Asit Krem',
    # --- Isntree / JUMISO / Ma:nyo / Maru.Derm / Mia Klinika ---
    'Isntree C-niacin Toning Cream', 'Isntree Cica Relief Ampoule',
    'Isntree Hyaluronic Acid Fresh Sun Serum', 'Isntree Yam Root Vegan Milk Cream',
    'Isntree Green Tea Fresh Cleanser',
    'Isntree Hyaluronic Acid Deep Moisture Water Mask',
    'JUMISO Niacinamide 2+ Oil Control Cream', 'JUMISO All Day Vitamin Cleanser',
    'Galac Whitening Vita Serum',
    # --- L'Oreal ---
    "L'Oreal Collagen Moisture Filler Ultra-light Moisturizing Lotion SPF 30",
    "L'Oreal Glass Skin Mask", "L'Oreal Men Expert Hydra Energy",
    "L'Oreal Paris Bright Reveal Vitamin C Glow Moisturizer",
    "L'Oreal Paris Wrinkle Expert Eye Treatment Cream",
    "L'Oreal Bright Reveal Dark Spot Exfoliant Peel", "L'Oreal Hyaluron Lip Oil",
    "L'Oreal Paris Age Expert 55+ Day Cream",
    "L'Oreal Paris Bright Reveal Dark Spot Exfoliant Peel",
    "L'Oreal Paris Revitalift Filler", "L'Oreal Revitalift Filler",
    "L'Oreal Paris Revitalift Filler",
    "L'Oreal Revitalift Hyaluronic Acid Hydrating Micellar Water",
    "L'Oreal Vitamin C Mask", "L'Oreal Revitalift Filler Hyaluron Gel-Cream",
    "L'Oreal Revitalift Vitamin C Brightening Cream",
    # --- La Mer ---
    'La Lotion Exfoliante', 'The Essential Tonic', 'The Moisturizing Fresh Cream',
    # --- La Roche Posay ---
    'Effaclar +m Purifying Foaming Cleanser', 'Effaclar A.Z.', 'Effaclar H',
    'Effaclar K+', 'Effaclar Purifying Foaming Gel',
    'Effaclar Duo (+)', 'Effaclar H Cleansing Cream',
    # --- The Ordinary / Vichy / Yves Rocher ---
    'The Ordinary Marine Hyaluronics', 'The Ordinary Niacinamide Powder',
    'Normaderm Serum-in-cleanser Daily Peeling', 'Bakuchiol Serum',
    # --- Bioderma ---
    'Sensibio AR', 'Sensibio Eye+', 'Sensibio H2O Eye', 'Sebium Kerato+',
    'Photoderm M SPF50+ Golden', 'Photoderm M SPF50+ Light',
    'Photoderm Spot SPF50+', 'Photoderm Sun Mist SPF50+',
    'Photoderm XDefense Ultra-Fluid SPF50+ Golden',
    'Photoderm XDefense Ultra-Fluid SPF50+ Light', 'Pigmentbio Daily Care SPF 50+',
    # --- Cosmed / Dr.Ceuracle ---
    'Cosmed Day to Day Gentle Cleansing Gel', 'Royal Vita Propolis 33 Ampoule',
]

# Turkce karakter tasiyanlar ayri: dosya ASCII kalsin diye kacisli yazildi
RED_ADLARI += [
    'Hydraphase Intense UV Riche Nemlendirici SPF 20',
    'Misel Su Ultra (Hassas Ciltler İçin)',
    'Vichy Minéral 89 SPF',
    'Aydınlatıcı Meyve Enzim Toz Peeling',
    'Centella Asiatica Yatıştırıcı Nemlendirici Milk Serum',
    'mia klinika Panthenol Bal ve Cicalı Hücre Yenileyici Leke, Kırışıklık Karşıtı Işıltı Veren Nemlendirici Yüz Maskesi',
    'Yoğun Nemlendirici Hyaluronik Asit Krem',
    'Sébium Kerato+',
    "L'Oréal Paris Bright Reveal Vitamin C Glow Moisturizer",
    "L'Oréal Paris Wrinkle Expert Eye Treatment Cream",
    "L'Oreal Paris Revıtalıft Filler",
]

# 3. TUR: kaynaklar arasi capraz dogrulamada CELISKI cikanlarin gozle incelemesi.
# 79 celiskinin 4'u gercek hata cikti (gerisi arka plan / cekim farki).
CAPRAZ_RED = [
    'Pirinç Özlü Aydınlatıcı Yüz Temizleme Jeli',     # foto: pirinc ozlu DUS jeli
    'DermAbsolu Defining Day Cream',                  # foto: DermAbsolu RESHAPING
    'Misel Su Ultra (Hassas Ciltler İçin',            # foto: Toleriane dermo-temizleyici
    'Clinique Take The Day Off Cleansing Milk',       # foto: goz/dudak makyaj temizleyici
    'Tea Tree Purifine Essence',                      # tanitim gorseli, urun belirsiz
    'Absolue Soft Cream',                             # foto: Absolue Longevity
]
RED_ADLARI += CAPRAZ_RED

# 4. TUR: BENZER katmaninin gozle incelemesi (10/23 sayfa).
# Fark kucuk oldugu icin dusuk riskli sanilan katmanda da hata cikti.
BENZER_RED = [
    'Heliocare 360 Water Gel SPF 50+',          # foto: Heliocare Sensation
    'Heliocare 360° Fluid Cream SPF 50+',       # foto: Heliocare Gel Oil-Free
    'Clinique Anti Blemish Solutions Cleansing Foam',  # foto: oil-control cleansing mask
    'Murad Retinol Youth Renewal Eye Serum',    # foto: goz maskesi paketi
    "L'Oreal Revitalift Filler",                # foto: kagit maske
    "L'Oreal Paris Revıtalıft Filler",          # foto: kagit maske
    'Clinique Take The Day Off Cleansing Milk', # foto: charcoal cleansing balm
]
RED_ADLARI += BENZER_RED

# 5. TUR: CELISKI 14 sayfa + BENZER 22 sayfanin tamami gozle incelendi.
# 177 karsilastirmadan 16'si yanlis cikti.
TUR5_RED = [
    # --- CELISKI ---
    'Bright Botanical Instant Brightening Emulsion SPF 30',  # foto: BB krem
    "L'Oreal Paris Age Expert 40+ Day Cream",                # foto: Yas Uzmani 50+
    'Effaclar DUO+M',                                        # foto: DUO+M PATCH (yama)
    'Heliocare 360 Water Gel SPF 50+',                       # foto: Color Gel Oil-Free
    'Heliocare 360° Fluid Cream SPF 50+',                    # foto: Color Gel Oil-Free
    # --- BENZER ---
    'Garnier Micellar Water Hyaluron',                       # foto: Hyaluron krem
    'Sensibio Micellar Cleansing Oil',                       # foto: Sensibio foaming gel
    'Clinique Anti Blemish Solutions Cleansing Foam',        # foto: cleansing gel
    'Effaclar Concentrado',                                  # foto: Toleriane Rosaliac
    'Clinique Take The Day Off Cleansing Milk',              # foto: cleansing balm
    'Bifida Biome Ampoule Toner',                            # foto: ampul (tonik degil)
    'Medik8 Crystal Retinal 1',                              # foto: Crystal Retinal 10
    'Murad Retinol Youth Renewal Eye Serum',                 # foto: sachet
    'Clinique Clinique For Men Face Wash',                   # foto: deodorant roll-on
    'Torriden DIVE IN Low Molecular Hyaluronic Acid Cleansing Water',
]
RED_ADLARI += TUR5_RED

# 6. TUR: Google + slug aramasindan gelen 76 yeni adayin gozle incelemesi.
# 64'u dogru, 12'si yanlis.
TUR6_RED = [
    'Antirougeurs Clean Soothing Cleansing Lotion',   # foto: Cleanance Hydra
    'Photoderm XDefense Ultra-Fluid SPF50+ Golden',   # duz beyaz, golden degil
    'Photoderm XDefense Ultra-Fluid SPF50+ Light',    # ayni gorsel
    'Sensibio Eye+',                                  # foto: Sensibio H2O eye
    'Clinique Acne Solutions Clinical Clearing Gel',  # foto: clearing CONCEALER
    'Clinique Pore Refining Solutions Correcting Serum',  # foto: fondoten
    'Revitalizing Supreme+ Global Anti-Aging Cell Power Eye Balm',  # foto: yuz kremi
    'Janssen Cosmetics Hyaluron Fluid',               # foto: ampul kutusu
    "L'Oreal Men Expert Hydra Energetic SPF15",       # foto: dus jeli
    "L'Oreal Men Expert Hydra Energy",                # foto: dus jeli
    "L'Oreal Revitalift Nights Cream Anti Aging",     # foto: Revitalift Lazer X3
    'Treatment Lotion Mask',                          # foto: tanitim gorseli
]
RED_ADLARI += TUR6_RED

# 7. TUR: Google Gorseller'den dogrudan gelen adaylarin gozle incelemesi
TUR7_RED = [
    'DermAbsolu Fundamental Day Cream',   # foto: DermAbsolu RESHAPING
    'Gentle Hair and Body Wash',          # foto: Tolerance Control losyon
]
RED_ADLARI += TUR7_RED

# 8. TUR: incidecoder adaylarinin gozle incelemesi (27 sayfa, 528 fotograf).
# Yves Rocher grubu 2. turun gevsek esiginden gecmis yanlis urunler.
TUR8_RED = [
    'The Ordinary Whitening Cream SPF 35',        # foto: VEZE marka tup
    'Vichy Creme Boost D’hydration 72h',          # foto: Mineral 89 kutusu
    'Crème de Jour Liftante',                     # foto: Riche Creme
    'Lotion AHA Régénérante',                     # foto: Lait Apaisant
    'Soin Regard Anti-Cernes',                    # foto: Elixir Botanique gunduz
    'Sérum Anti Taches',                          # foto: Anti-Age Global serum
    'La Mer Cream De La Mer',                     # foto: urun degil, kese
    "L'Oreal Revitalift Day Cream Fragrance Free",  # foto: blog gorseli
]
RED_ADLARI += TUR8_RED


# 9. TUR: ikinci parti adaylarin gozle incelemesi.
# Not: buradaki adlardan bazilari daha onceki turlarda da reddedilmisti; o
# zaman baska bir fotograf reddedilmisti, simdi yerine gelen yenisi de yanlis.
# Bu yuzden anahtar tur adiyla birlikte tutulur (asagida TUR_ETIKET).
TUR9_RED = [
    'Gentle Hair and Body Wash',            # foto: Aveeno Baby bebek sampuani
    'Tolerance Control Soothing Eye Contour Cream',  # foto: yuz kremi, goz degil
]
RED_ADLARI += TUR9_RED
TUR_ETIKET = {a: 'tur9' for a in TUR9_RED}

# 10. TUR: ikinci parti (138 fotograf, 7 sayfa) gozle incelendi. 8 hata.
TUR10_RED = [
    'Clinique Smart Night Custom-Repair Moisturizer- Very Dry To Dry Skin (Discontinued)',
                                              # foto: Smart SPF 15 GUNDUZ kremi
    u'kne & Leke Karşıtı Arındırıcı Aydınlatıcı Tonik',  # foto: Anyong marka kit
    'Contour des Yeux Liftant',               # foto: urun degil, reklam gorseli
    'Isntree Green Tea Fresh Mist',           # foto: Green Tea Fresh SERUM
    'Isntree Sensitive Balancing Sun Protection + Spf50+ Pa++++',
                                              # foto: Hyaluronic Acid Natural Sun Cream
    'JUMISO Pore-rest Lha Sebum Control Facial Cream',   # foto: Pore-rest BHA temizleyici
    'C Vitamini Isilti Aktive Edici Serum',   # foto: Anti-Cernes kapatici (makyaj)
    'Creme Anti-Rides Bienfaisante Jour',     # foto: Riche Creme Grand Soin
]
RED_ADLARI += TUR10_RED
TUR_ETIKET.update({a: 'tur10' for a in TUR10_RED})

# 11. TUR: yerine konan fotograflarin kontrolu - 3'u hala yanlis cikti.
TUR11_RED = [
    'Clinique Smart Night Custom-Repair Moisturizer- Very Dry To Dry Skin (Discontinued)',
                                          # foto: Smart Clinical Repair (baska urun)
    'Isntree Green Tea Fresh Mist',       # foto: Green Tea Fresh TONER
    u'Crème Anti-Rides Bienfaisante Jour',  # foto: yine Riche Creme
]
RED_ADLARI += TUR11_RED
TUR_ETIKET.update({a: 'tur11' for a in TUR11_RED})

VAZGEC_ADLARI_EK = [
    'Clinique Take The Day Off Cleansing Milk',
    'Murad Retinol Youth Renewal Eye Serum',
    'Clinique Anti Blemish Solutions Cleansing Foam',
]

# 2. TUR: yerine gelen aday DA yanlis cikanlar -> bu urunler icin arama durur.
VAZGEC_ADLARI = [
    'Pediatrics Lotion SPF50+', 'Photoderm M SPF50+ Light', 'Photoderm Spot SPF50+',
    'Photoderm Sun Mist SPF50+', 'Photoderm XDefense Ultra-Fluid SPF50+ Golden',
    'Photoderm XDefense Ultra-Fluid SPF50+ Light', 'Sensibio AR',
    'Clinique Acne Solutions Cleansing Foam', 'Clinique Acne Solutions Cleansing Gel',
    'Clinique All About Clean 2-in-1 Cleansing + Exfoliating Jelly',
    'Clinique All About Clean Facial Foaming Soap',
    'Clinique All About Clean Micellar Milk (Dry Skin)',
    'Clinique All About Clean Micellar Milk (Oily Combination Skin)',
    'Clinique Clarifying Lotion 4', 'Clinique Even Better Brightening Essence Lotion',
    'Clinique For Men Face Scrub', 'Clinique For Men Moisturizing Lotion',
    'Clinique Moisture Surge Hydrating Lotion', 'Clinique Smart Treatment Oil',
    'Clinique Take The Day Off Cleansing Balm', 'Clinique Take The Day Off Cleansing Oil',
    'Clinique Take The Day Off Cleansing Oil (Discontinued)',
    'Revitalizing Supreme+ Global Anti-Aging Cell Power Eye Balm',
    'Garnier BHA+ Niacinamide Sheet Mask', 'Garnier Hyaluron Barrier Repair Water Gel',
    'Garnier Micellar Vitamin C Cleansing Water', 'Garnier Salicylic Cleanser',
    'Garnier Super UV Hyaluronic Acid SPF50+ Protection Fluid',
    'Garnier Vitamin C + Serum Face Wash',
    'Garnier Vitamin C Night Cream (yoghurt Sleeping Mask)',
    'Heliocare Advanced Cream SPF 50', 'Isntree Hyaluronic Acid Fresh Sun Serum',
    'JUMISO All Day Vitamin Cleanser', 'JUMISO Niacinamide 2+ Oil Control Cream',
    'Janssen Cosmetics Purifying Mask', "L'Oreal Glass Skin Mask", "L'Oreal Hyaluron Lip Oil",
    "L'Oreal Men Expert Hydra Energy", "L'Oreal Paris Age Expert 55+ Day Cream",
    "L'Oréal Paris Bright Reveal Vitamin C Glow Moisturizer",
    "L'Oreal Revitalift Filler Hyaluron Gel-Cream",
    "L'Oreal Revitalift Hyaluronic Acid Hydrating Micellar Water",
    "L'Oreal Revitalift Vitamin C Brightening Cream", "L'Oreal Vitamin C Mask",
    'The Moisturizing Fresh Cream', 'Effaclar A.Z.', 'Effaclar Duo (+)',
    'Effaclar H', 'Effaclar H Cleansing Cream', 'Effaclar Purifying Foaming Gel',
    'Hydraphase Intense UV Riche Nemlendirici SPF 20',
    'Misel Su Ultra (Hassas Ciltler İçin)',
    'The Ordinary Niacinamide Powder', 'Vichy Minéral 89 SPF',
]
VAZGEC_ADLARI += VAZGEC_ADLARI_EK
# NOT: red artik urun bazli. Vazgecme esigi kalkti - iki tur yanlis cikmasi
# fotografin kaynakta olmadigi anlamina gelmiyordu, global red yuzundendi.
VAZGEC_ADLARI = []


def main():
    vazgec_modu = '--vazgec' in sys.argv
    d = json.load(open('analiz/yeni_fotograflar.json', encoding='utf-8'))
    ada_gore = {}
    for x in d:
        ada_gore.setdefault(x['ad'].strip().lower(), []).append(x)

    try:
        red = json.load(open('analiz/red_listesi.json', encoding='utf-8'))
    except Exception:
        red = {}
    for k, v in list(red.items()):
        if isinstance(v, str):
            red[k] = [v]

    import difflib
    tum_adlar = list(ada_gore)

    def bul(ad):
        """Once birebir, olmazsa yakin ad. Iki aday yakinsa risk alma."""
        a = ad.strip().lower()
        if a in ada_gore:
            return ada_gore[a]
        y = difflib.get_close_matches(a, tum_adlar, n=2, cutoff=0.82)
        if not y:
            return None
        if len(y) > 1:
            p1 = difflib.SequenceMatcher(None, a, y[0]).ratio()
            p2 = difflib.SequenceMatcher(None, a, y[1]).ratio()
            if p1 - p2 < 0.06:          # iki aday da yakin, karistirma
                return None
        return ada_gore[y[0]]

    # Her ad YALNIZCA BIR KEZ uygulanir. Aksi halde her calistirmada o urunun
    # yeni (henuz incelenmemis) adayi da reddediliyor, iyi yedekler eleniyordu.
    UYGULANAN = 'analiz/red_uygulanan.json'
    try:
        uygulanan = set(json.load(open(UYGULANAN, encoding='utf-8')))
    except Exception:
        uygulanan = set()

    adlar = VAZGEC_ADLARI if vazgec_modu else RED_ADLARI
    etiket = 'vazgec:' if vazgec_modu else 'red:'
    def anahtar(a):
        return etiket + TUR_ETIKET.get(a, '') + a
    adlar = [a for a in adlar if anahtar(a) not in uygulanan]
    print('uygulanacak yeni ad: %d  (daha once uygulanan: %d)'
          % (len(adlar), len(uygulanan)))
    yeni, bulunamadi, detay = 0, [], []
    for ad in adlar:
        kayitlar = bul(ad)
        if not kayitlar:
            bulunamadi.append(ad)
            continue
        for x in kayitlar:
            liste = red.setdefault(x['id'], [])
            if x['foto'] in liste:
                continue
            liste.append(x['foto'])
            yeni += 1
            detay.append((x['marka'], x['ad'], x['kaynak'], x['kaynak_tam_ad'][:80], x['foto']))

    for a in adlar:
        uygulanan.add(anahtar(a))
    json.dump(sorted(uygulanan), open(UYGULANAN, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    json.dump(red, open('analiz/red_listesi.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)

    if vazgec_modu:
        try:
            vz = set(json.load(open('analiz/vazgecilenler.json', encoding='utf-8')))
        except Exception:
            vz = set()
        for ad in VAZGEC_ADLARI:
            for x in ada_gore.get(ad.strip().lower(), []):
                vz.add(x['id'])
        json.dump(sorted(vz), open('analiz/vazgecilenler.json', 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)
        print('vazgecilen urun: %d  (artik aday aranmayacak)' % len(vz))

    print('bu turda reddedilen adres : %d' % yeni)
    print('etkilenen urun            : %d' % len(red))
    print('toplam reddedilen adres   : %d' % sum(len(v) for v in red.values()))
    if bulunamadi:
        print('listede bulunamayan ad (%d):' % len(bulunamadi))
        for b in bulunamadi[:10]:
            print('   ', b)

    with io.open('analiz/reddedilenler.csv', 'a' if vazgec_modu else 'w',
                 encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        if not vazgec_modu:
            w.writerow(['marka', 'urun_adi', 'kaynak', 'reddedilen_kaynak_adi', 'reddedilen_adres'])
        for r in detay:
            w.writerow(r)
    print('-> analiz/red_listesi.json + reddedilenler.csv')


if __name__ == '__main__':
    main()
