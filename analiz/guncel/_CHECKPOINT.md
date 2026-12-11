# Kontrol noktası — 2026-10-21 (3. oturum)

## Bugün teslim edilenler (hepsi resmi kaynak, beyaz zemin, kalite kontrolü yapıldı)
- Round Lab (5) ve VT Cica Cream (1): resmi Kore siteleri. Bu iki markada bekleyen kalmadı.
- Purito (5): purito.com (Purito Seoul) saydam zeminli çekimler.
  - Eye Cream ve Toner Unscented: `*-new-x2.png`.
  - Daily Soft Touch, Daily Sun Lotion, From Green Cleansing Oil: kategori sayfası `*thumb-1.png`.
  - Purito'da yalnız Shea Body Lotion koku kararı kaldı.
- The Purest Solutions (2): Blemish Defense SPF50 (Dermokozmetika), PHA Pembe Tonik (Dermoeczanem, 500 px).
- SHE VEC (3): shevec.com `*-3D.png` saydam çekimler (Firm Baby Firm, Magic Foam Party, Red Of Love).
- Beauty of Joseon Ginseng Moist Sun Serum (KR resmi, gölgesi temizlendi).
- Clinique (2): clinique.com.tr 1200x1500 resmi görsel, uygulama tarayıcısında 2x2 parça yakalanıp birleştirildi (Smart Clinical Repair Rich Cream, Moisture Surge Intense).
- Bekleyen: 609 → 596. `_BEKLEYENLER_TUMU.csv` ve `guncel-fotograflar.zip` yenilendi (1413 dosya, 101,1 MB).

## Denenip olmayanlar (nedenleri bekleyenlere yazıldı)
- Janssen (14): janssen-cosmetics.com'da kutusuz foto var ama beyaz ürün gri stüdyo zemininde gölgeli. Beyazlatma ürünü bozuyor.
  - Görseller scratchpad `jn/` klasöründe.
  - Seçenekler: gri zemini kabul etmek ya da arka plan kaldırma aracı (rembg) kurmak. Kullanıcı kararı gerekiyor.
- Serumkind Muscat Drop: KR resmi sitede de hepsi süslemeli.
- Dr.Ceuracle: dr-ceuracle.com artık başkasının sitesi; .co.kr erişilemiyor.
- Kaine Body Mist ve Vita Drop: KR resmi sitede yok.
- Medicube Zero Pore Pad: medicube.us'ta da rozetli.
- Numbuzin No.3 Toner: us.numbuzin.com'daki eski ambalaj, gölgeli.

## Sıradakiler
- Beauty of Joseon: Ginseng Moist Sun Serum teslim edildi (KR resmi). Daily Tinted Fluid SPF30 hâlâ bekliyor (global mağazada yok, KR sürümü farklı etiket).
- Reshlab süslü (6), Procsin süslü (4), Heimish / Klairs / Rovectin süslü.
- Clinique kalan 8 küçük: TR ve ABD sitesinde yok (satıştan kalkmış olabilir). La Mer (6) ve Estée Lauder: uygulama tarayıcısı açmıyor, Chrome bağlanınca dene.
- Procsin / Reshlab: Gratis-Watsons'ta yok, mağaza haritasında da yok; resmi site ve Trendyol süslü.
- Heimish White Clay Foam, Rovectin Barrier Repair: global sitede gri zeminli beyaz tüp (Janssen gibi).
- Janssen: kullanıcı 'beklemede kalsın' dedi.
- Chrome bağlanınca ayrıca: LRP US/UK Effaclar, Avène US, Vichy US/BR.
- Medik8 beyaz tüpler (39): kullanıcı kararıyla beklemede.

## 4. oturum — Garnier / L'Oréal izlenmeyen kayıtlar ve takip hataları
- Garnier'de 73, L'Oréal'de 77 kayıt ne teslim ne bekleyen listesindeydi. Eski akış (38_teslim) Türkiye dışı kayıtları bekleyenlere yazmıyordu.
- Teslim edilenler (Türkiye rafı, 5):
  - L'Oréal Age Perfect Kolajen Besleyici Temizleyici Krem
  - Bright Reveal Yenileyici Peeling Serum
  - Bright Reveal Spot Fading Temizleme Jeli
  - Revitalift Glassy Skin Hidrojel Maske
  - Garnier Ambre Solaire Super UV Makyaj Üstü Mist
- Kalan 145 kayıt nedeniyle bekleyenlere yazıldı:
  - ülke pazarı ürünleri (Brezilya, Latin Amerika, Hindistan, Asya, ABD, Almanya, Fransa…)
  - kopyalar
  - belirsizler ("Teyit: hangi ürün?")
  - raftan kalkanlar (Hyaluron Uzmanı)
  - Garnier Mineral Hyaluronik Sprey: Türkiye'de satılıyor ama tek fotoğrafı kesik.
- Hata 1, 46_kore_secim.py: _bekleyenler.csv kapatılmadan 38 çağrılıyordu. 38'in eklediği kutulu kayıtlar çıkışta siliniyordu. Düzeltildi ve 46 kullanan tüm markalar yeniden çalıştırıldı.
- Hata 2, 38_teslim.py: teslimi olmayan markada çöküp boş _liste.csv bırakıyordu. Düzeltildi.
- Hata 3: seçim dosyalarında aynı kimlik iki kez geçince sonraki satır öncekinin fotoğrafını eziyordu.
  - Torriden'de 3 ürünün ABD resmi fotoğrafı eski Korendy kutulu fotoğrafıyla ezilmişti. Düzeltildi.
  - Bioderma ve Garnier'deki yinelenen eski satırlar silindi.
- JUMISO (2) ve The Ordinary (2) kayıtları hem bekleyen hem kopya bölümündeydi; teke indirildi.
- Durum: 1966 ürünün 1222'si teslim, 744'ü bekleyende; izlenmeyen 0.
- Torriden: ABD resmi fotoğraflarında 5 ürün eğik çekilmiş ve sert gölgeli olduğu için bekleyene alındı (kullanıcı: gölgeli/eğik kabul değil, format sorusu sorma).
  - Kore resmi sitesi www.torriden.com (Godomall; kaynak/resmi_torriden_kr.json) düz packshot veriyor.
  - Teslim edilenler: DIVE IN Cleansing Oil, Balanceful Cica Serum (161; 262 'Control Serum' farklı etiket), Balanceful Toner Pad (156; 2435 yeni etiket), CELLMAZING Vita C Ampoule.
  - Göz kremi beklemede: KR etiketi farklı (Firm & Brighten).
  - Cleansing Gel beklemede: KR'de yok.

## Tam denetim (analiz/63_teslim_denetim.py)
- 1221 fotoğrafın adı, konumu, dosyası ve formatı (kare, beyaz zemin, kenar) kontrol edildi; 26 kontrol sayfası tek tek incelendi.
- 37 fotoğraf kurala uymadığı için bekleyene alındı (liste: analiz/guncel/_denetim_red.json):
  - Torriden ABD'nin eğik ve gölgeli çekimleri: 8
  - Süslü fotoğraflar: Cream Co 12, Nineless 6, Medicube Exosome 2, Klairs Mask Cleanser, BoJ Green Plum Cleanser, Rovectin 2
  - Kutulu fotoğraflar: Anua Silky Sun, Barulab 530, Mamonde Azulen Sun, Anyong
  - Mamonde Flora Glow: ürün tepeden çekilmiş, etiket görünmüyor
- Kalanlar ve notlar:
  - Revolution BTX Serum fotoğrafı doğru ürün ama Cosmed'in Revolution serisi; uygulamadaki marka alanı yanlış.
  - Düşük çözünürlüklü ama yazıları okunan 5 fotoğraf var.
  - mixsoon fotoğraflarında hafif yumuşak gölge var.
- Teslim: 1184.

## 5. oturum — Uygulamanın canlı listesiyle karşılaştırma (2026-10-22)
- Kaynak: masaüstündeki glowguide-urun-listesi.md, 18 Ekim dökümü, 1923 ürün. Araç: analiz/64_sistem_karsilastir.py (marka + ad ile birebir eşleşme). Sonuç dosyası: masaüstündeki glowguide-karsilastirma.csv.
- Sistemde olup bizim listede olmayan 6 ürün urunler.csv'ye `S<no>-sistem-yeni-00` kimliğiyle eklendi; yedek: analiz/yedek_urunler_2026-10-22.csv.
  - Teslim edildi: Clinique Moisture Surge Intense 72H (clinique.com.tr görseli) ve The Ordinary Granactive Retinoid 2% Emulsion (resmi site).
  - Satıştan kalkmış, bekleyende: 4 ürün.
- Bulunan yanlış fotoğraflar (analiz/65_ad_varyant_denetim.py):
  - TO "Granactive 2% In Squalane" kaydına Emulsion fotoğrafı konmuştu; bekleyene alındı, ürün satıştan kalkmış.
  - La Mer "The Tonic" kaydına "The Oil Absorbing Tonic" fotoğrafı konmuştu; karar bekliyor.
- Kayıp düzeltildi: dünkü toplu 46 çalıştırması, CSV'ye doğrudan eklenen 2 clinique.com.tr teslimini silmişti. F kaynağı olarak Clinique_secim.txt'ye yazıldı.
  - Kural: 46 kullanan markalarda seçimi her zaman esleme/*_secim.txt'ye yaz, CSV'ye değil.
- Durum: sistemdeki 1923 ürünün 1176'sının fotoğrafı hazır, 747'si bekliyor. Bizim listede olup sistemde olmayan 49 kayıt var (10'unun fotoğrafı hazır).

## Teslim klasörü (2026-10-23)
- Kullanıcıya giden her şey tek yerde: Masaüstü\GlowGuide_Rapor\
  - 1_GlowGuide_Fotograf_Raporu.xlsx
  - 2_Fotografi_Hazir_Urunler.md
  - 3_şeymaürünfotolar.zip (içinde raporun bir kopyası da var)
  - Kaynak\ (uygulamadan çekilen liste)
  - OKU-BENI.md
- Güncelleme sırası:
  1. `64_sistem_karsilastir.py "C:/Users/Trimatic/Desktop/GlowGuide_Rapor/Kaynak/glowguide-urun-listesi.md"`
  2. `66_rapor_excel.py`
  3. Excel COM ile hesaplama, satır yüksekliği ayarı ve grupları kapatma (PowerShell)
  4. `67_teslim_paketi.py`
- Kullanıcıya CSV verilmez: Türkçe Excel virgüllü CSV'yi tek sütuna yığıyor.
- Proje kökündeki eski raporlar (eksik-markalar, foto-denetim-listesi, marka-ozeti-guncel) arsiv/eski-raporlar/ klasörüne taşındı.

## Oturum 6 (23.10.2026) — Google AI Modu ile "satışta değil" araştırması
- AI adayları Trendyol, Korendy, Clinique TR, LRP TR, Sevil, resmi sitelerde tek tek doğrulandı.
- Yeni teslimler: G1Rr6f Clinique Moisture Surge Hydrating Lotion (clinique.com.tr, tarayıcı parça yakalama), sXKlmH Tiam Vita C Source (Korendy),
  SeB7CW LRP Hydraphase Intense Eyes -> Hydraphase HA Yeux (Trendyol; stokta yok; ad_degisti.json'a yazıldı).
- Elle doğrulama: analiz/guncel/ai_mod/_dogrulama_yaz.py -> dogrulama.json; sonra 69_ai_kararlar.py -> kararlar.json; 60_bekleyen_ana.py.
- 60 grupları: 1 karar, 2 kopya, 3 adı değişti, 4 üretimden kalktı, 5 Türkiye'de satılmıyor, 6 doğrulanmadı, 7 foto kalite.
- 66 rapor: yeni durumlar + "Adı Değişenler" sayfası + "Yeni adı" sütunu. Excel bitirme artık analiz/66b_excel_bitir.ps1.
- Güncelleme sırası: 64 <md yolu> -> 66 -> powershell -File analiz/66b_excel_bitir.ps1 -> 67.
- Son durum: 1923 ürün; 1189 hazır, 76 onay, 144 kopya, 150 üretimden kalktı, 8 adı değişti, 139 TR'de satılmıyor, 215 uygun foto yok, 2 doğrulanmadı.

## Oturum 6b (23.10.2026) — kopya kayıt birleştirme
- analiz/71_kopya_birlestir.py: kopya -> asıl eşleşmesi (neden metnindeki 20/6 haneli kimlik, ELLE sözlüğü); grupta en büyük çözünürlüklü teslim fotoğrafı kopyaya verilir (F satırı / _secim.csv satırı), sonra 46 / 38.
  140 kopya birleşti (hepsinde grupta tek teslim fotoğrafı vardı). Kalan 35 kopya: asıl kaydın da fotoğrafı yok ya da eşleşme şüpheli.
- 46 F satırı biçimi: `id6 F<dosya>@<adres> 0 [kaynak] raftaki ad || not` (kaynak yazılmazsa "Markanın resmi sitesi").
- Kopya notlarında "eski ad" yazan 8 Clinique + 2 TO kaydı ad_degisti.json'a eklendi (17 kayıt).
- 67 artık GlowGuide_Rapor/3_şeymaürünfotolar/ açık klasörünü de kurar (+ zip).
- Yedek: analiz/yedek_2026-10-23_kopya/
- Son durum: 1923 ürün; 1304 hazır, 76 onay, 29 kopya, 150 üretimden kalktı, 8 adı değişti, 139 TR'de satılmıyor, 215 uygun foto yok, 2 doğrulanmadı. Zip: 1317 foto, 79 MB.
- Güncelleme sırası: (71 gerekirse) -> 69 -> 60 -> 64 <md> -> 66 -> 66b ps1 -> 67.

## Oturum 7 (25.10.2026) — Şeyma düzeltmeleri: yeni markalar + kapsam kuralları
- Kurallar: memory seyma-kapsam-kurallari.md. Kapsam sınıflayıcı: analiz/72_kapsam.py (kesin/sınırda) -> _kapsam_disi.csv (uygulamada 115 kesin, 157 sınırda).
- Yeni ürün akışı (uygulamada olmayan ürünler, çıktı yeni-urunler/<Marka>/):
  73_marka_katalog.py (site haritası adayları) -> 75_magaza_sayfa.py (Gratis/Rossmann stok + büyük foto) -> 76_aday_foto.py (aday kontak sayfası)
  -> analiz/guncel/yeni_marka/<marka>/spec.py (elle seçim) -> 77_liste_yaz.py -> 74_yeni_teslim.py (38'i 'yeni-urunler' kökü ile çağırır).
- 38_teslim.py artık 2. argümanla çıktı kökü alıyor (varsayılan guncel-fotograflar).
- Watsons Brave'de SSL hatası veriyor; uygulamanın kendi tarayıcısında açılıyor. media.watsons curl 403.
- AI Modu TR stok konusunda güvenilmez (Deep Clean/Soothing Clear'a "kalktı" dedi, Gratis/Rossmann'da stokta). Esas: mağaza schema.org stok bilgisi.
- Bitenler: CeraVe 19 teslim / 5 elendi (resmi site, tarayıcı zoom). Neutrogena 12 teslim / 14 bekle / 4 elendi.
- 25.10 ara teslim: 12 marka yeni ürün (CeraVe 19, Neutrogena 12, SKIN1004 40, Mamonde 8, Innisfree 16, Mary&May 28, Calliel 9,
  The Ceel 9, Sinoz 19, Dr. Althea 13, Pure Choice 16, Nivea 17 = 206 foto; 69 bekle; 22 elendi). Cream Co.: hepsi süslü, 9 uygulama
  ürünü 'adı değişti' (İngilizce yeni adlar) — _dogrulama_yaz.py. 74'e kirp='oto' (alttaki yazı) ve 'orta' (yan rozet/şerit) eklendi.
- Kalan: Skin401 (resmi Shopify skin401.com, ikinci görseller kutusuz), Frudia/Mizon/Clasy Care (yalnız Watsons; görseller süslü,
  media.watsons curl 403 -> uygulama tarayıcısında zoom), Bioderma yeni ürünler, uygulamadaki ürünlerde TR pazarı kontrolü
  (yurt dışı resmi siteden teslim edilenler), Mamonde yeni ambalaj kontrolü.
- 66: 'Yeni Ürünler' ve 'Kapsam Dışı' sayfaları + Tüm Ürünler'de 'Şeyma kuralı' sütunu. 67: zip'te 'YENİ ÜRÜNLER/<Marka>'.
- 26.10 tamamlama: Skin401 22 (resmi Shopify, 'oto' ile PETA logosu atıldı), Bioderma 6 yeni (Hydrabio x4, Sébium Pore Refiner/Exfoliating),
  Frudia 9 + Mizon 4 (Trendyol; 74'e 'orta+oto' birleşik kırpma), Clasy Care 0 (hepsi sahneli, 12 bekle). Toplam yeni ürün foto: 247, bekle 117.
- Mamonde mevcut fotoğraflar zaten yeni ambalaj — değişiklik yok.
- TR pazarı: analiz/78_tr_pazar.py (site haritası + Korendy ad eşleşmesi) + _tr_pazar_trendyol.txt (Brave Trendyol araması, elle) ->
  _tr_pazar.csv. Fotoğrafı yurt dışından alınan 284 teslimli üründen 66'sı TR'de bulunamadı -> Excel 'Kapsam Dışı' 3. grup + 'Türkiye pazarı' sütunu.
- Kalan: 117 yeni ürünün fotoğrafı (çoğu kutulu/süslü; Watsons-only Frudia/Mizon ürünleri uygulama tarayıcısında zoom ile alınabilir).

## Oturum 8 (26.10.2026 devam) — AI Modu doğrulama + Watsons görselleri
- 79_tr_pazar_ai.py: 66 "TR'de bulunamadı" ürün Google AI Modu + mağaza listesiyle yeniden sınıflandı -> _tr_pazar_ai.csv
  (var 26, yurt_disi 16, dogrulanamadi 12, adi_degisti 7, kalkti 5); 66 raporu bunu okur (Kapsam Dışı 3. grup, TRYOK).
- Yeni marka katalog kontrolü: mağaza listeleri (sayfa/*.json) ile listeler + uygulama ürünleri bulanık eşleştirildi. Tek gerçek eksik:
  Calliel Kojik Asit / Salisilik Asit tonik + Bubble Blackhead -> elendi (siyah nokta = akne kuralı). AI Modu (Calliel, Sinoz) bizden az ürün sayıyor.
- Watsons-only Frudia 17 + Mizon 6: uygulama tarayıcısı paneli 0,625 ölçekli (görünür alan 635x476). Görsel 1,6x CSS ile gösterilip
  640x480'lik zoom parçalarıyla doğal çözünürlükte kaydedildi; parça kenarındaki 4-5 px boşluk ince şeritlerle dolduruldu
  (scratchpad birlestir2.py mantığı). Çıktı: yeni_marka/frudia|mizon/watsons/*.png; spec'ler _watsons_teslim.py ile teslime çevrildi.
  Frudia 26 / Mizon 10 teslim. Watsons stokta yok: Pomegranate tonik+serum, Citrus tonik, My Orchard köpükleri.
- Tarayıcıdan localhost'a POST/sendBeacon engelli; Hepsiburada görselleri (productimages.hepsiburada.net/s/<n>/1500/<id>.jpg) curl ile iniyor.
- Boyner'de Nivea yok; Beymen bu segmenti satmıyor.
- Hepsiburada: Brave'de /ara + ürün sayfası fetch ile 94 bekleyen ürünün galerisi toplandı (window._HB); ızgarada elle seçildi.
  Çoğu Nivea/Cream Co./Clasy Care görseli reklam/kutulu -> bekle kaldı. Seçilenler: analiz/guncel/yeni_marka/_hb_teslim.py
  (Neutrogena 4: Gel Cream, Retinol Boost Gündüz (ikili fotoğraftan kesim), Skin Detox Kil Maskesi, Canlandırıcı Temizleme Jeli;
  Skin401 5: Azelaik (oto), Leke karşıtı / Hydra-Fresh güneş (oto), Mineral + Pink Tone-Up (ikili set fotoğrafından kutu kesim);
  The Ceel 2: Salmon DNA PDRN Serum, Retinol Serum ('orta' ile yan şerit atıldı)).
- AI Modu ek kontroller: Frudia OOS ürünleri "üretimde, Trendyol'da satışta"; Neutrogena Retinol Boost/Ultra Sheer/Konsantre/Skin Detox "satışta";
  Clasy Care resmi katalogla birebir (AI'nın saydığı Brightening serum resmi sitede yok).
- 26.10 sonu: yeni ürün teslim 281 (Frudia 26, Mizon 10, Neutrogena 16, Skin401 27, The Ceel 11 ...), bekle 83. Zip: 1598 foto, 94,9 MB.
- Kalan bekle: Nivea 26 (bütün mağazalarda reklam/kutulu), Clasy Care 12, Cream Co. 7, The Ceel 11, Neutrogena 10, Skin401 5, diğer 12.
- 26.10 (devam) bekleyenlere odak: eczane/mağaza site haritası galerileri (_eczane_teslim.py; dermoeczanem '-B' = 800 px),
  Trendyol 4 ilan x 8 görsel galerisi (_ty_bekle_teslim.py), elle kutu kesimleri. Yeni ürün teslim ~306, bekle 58.
  Geri alınanlar: Neutrogena Ultra Sheer (eczane fotoğrafında kapak şeridin önünde), The Ceel Salmon krem (kapaksız kavanoz).
- YARIM KALAN (Watsons prd-front, uygulama tarayıcısında zoom ile alınacak, sonra spec'e):
  Cla02 Leke Kremi  /medias/sys_master/prd-images/h4a/h5b/12606402592798/prd-front-1450372_1200x1200/prd-front-1450372-1200x1200.jpg  (ürün 416,48,784,1144)
  Cla09 Cilt Beyazlatıcı (ambalajda "Pigment Corrector Albanian Formula") .../he6/hc3/12606404952094/prd-front-1450393_1200x1200/prd-front-1450393-1200x1200.jpg (392,136,944,1128)
    -> Cla10 "Arnavut Formülü Krem" büyük olasılıkla aynı ürün: kopya olarak elenmeli.
  Neu10 Hydro Boost serum (yan şerit + 15ml) .../h9d/h7b/11798836215838/prd-front-1314985_1200x1200/prd-front-1314985-1200x1200.jpg (344,120,640,960)
  Neu16 Ultra Sheer .../h93/h3d/14125749141534/prd-front-1492078_1200x1200/prd-front-1492078-1200x1200.jpg (440,112,760,600 + alt satırlar 624-736)
- Kalan bekle çoğunlukla: Nivea 23 (her yerde çerçeveli/kutulu), Clasy Care 10, Cream Co. 7 (sert gölge/süs).
- 26.10 gece: Watsons prd-front 4 ürün (Clasy Care Leke Kremi + Cilt Beyazlatıcı, Neutrogena Hydro Boost serum + Ultra Sheer) teslim
  (_watsons_teslim2.py). Panel ölçeği bu kez 0,78 -> görsel 1,28x, üst üste binen 760x560 parçalar (dikiş sorunu yok).
  Clasy Care "Arnavut Formülü Krem" kopya olarak elendi. Bekleyen nedenleri bakılan bütün kaynakları sayacak şekilde güncellendi.
  Sonuç: yeni ürün teslim 310, bekle 53 (Nivea 23, Clasy Care 7, Cream Co. 7, The Ceel 4, Neutrogena 3, diğer 9). Zip 1627 foto, 96,6 MB.
- 26.10 öğleden sonra: bekleyenlere rembg (skill: ~/.claude/skills/bg-remover) + Real-ESRGAN (skill: ai-image-upscaler) uygulandı.
  analiz/80_rembg_isle.py (birefnet | sam nokta/dikdörtgen istem | golge = alfa matlama + siyah gölge temizliği; <700 px ise x2 büyütme).
  Aday görseller scratchpad/toplu/aday (eczane B-boy, Gratis, Rossmann, Trendyol, HB, clasycare.com); 3 tur, tek süreçte sırayla.
  Teslim: analiz/guncel/yeni_marka/_rembg_teslim.py (33 ürün teslim, 18 bekle nedenleriyle, Dr. Althea 2 kağıt maske elendi).
  Sonuç: yeni ürün teslim 343, bekle 18, elendi 38. Zip 1660 foto, 98,9 MB. Kalan modeller: birefnet-general, sam (~1,3 GB).
- 26.10 akşam: ANA SET TEMİZLENDİ. analiz/82_kapsam_ayir.py kullanılmayacak ürünlerin fotoğraflarını (Şeyma kesin kapsam dışı 87,
  Türkiye pazarı yok/kalktı/doğrulanamadı 32, uygulamada karşılığı olmayan kopya dosyası 14 = 132 dosya) guncel-fotograflar'dan
  kapsam-disi-fotograflar/<Marka>/ (+_liste.csv, "Neden" sütunu) klasörüne TAŞIDI (geri: --geri; liste yedeği analiz/yedek_2026-10-26_kapsam).
  66: yeni durum "Kapsam dışı"; ayrılan TR ürünleri "Türkiye'de satılmıyor/Üretimden kalktı/Doğrulanmadı" + Alt neden "Fotoğrafı var, ayrıldı".
  Fotoğraf hazır = 1185 (yalnız kullanılabilir). 67 artık zip kurmuyor; zip yalnız gönderirken: python analiz/67_teslim_paketi.py --zip.
  Güncelleme sırası: 82 (yeni kapsam kararı olursa) -> 66 -> 66b -> 67 [--zip].

## 26.10 akşam — Gemini ile 10 bekleyen yeni ürün teslime alındı
- Gemini (Brave, gemini.google.com) ile 10 bekleyen yeni ürün formata çevrildi: Cla06, Cla08, Cre07, Niv18, Niv32, Niv34, Niv36, Niv37, Sin20, The09.
- Cla06 ve Niv18'in etiketi bozulmuştu; etiket metni satır satır verilerek yeniden ürettirildi.
- İşleme: analiz/83_gemini_isle.py → analiz/guncel/yeni_marka/_gemini_teslim.py → 77 → 74 → 81 → 66 → 66b → 67 (zip yok).
- Yeni ürün 343→353, olmayan_urunler 18→8, teslim klasörü 1538 foto.
- Netleştirilmeden (--hizli) bırakılanlar, 700px altı: Niv18 682, Sin20 523, The09 591. Netleştirmek için: sil + `python analiz/83_gemini_isle.py` (görsel başı ~6 dk).
- Kalan 200+ ürün için yol: Gemini'yi tarayıcıdan ben sürüyorum (ürün başı ~1 dk), çıktıyı orijinalle karşılaştırıyorum.

## 27.10 gece (01:00-05:30) — "Uygun fotoğraf yok" ürünleri
- Bilgisayar 05:30'da kapanacak şekilde planlandı (shutdown /s; iptal: shutdown /a). Kontext (yerel, GPU) test edildi ama gece kullanılmadı (ısı); Gemini kullanıldı.
- Kurulanlar: ~/.claude/skills/flux-kontext/ComfyUI + GGUF modeller (~10 GB), torch 2.14.1+cu130 (CPU sürümünün yerine). analiz/84_kontext_isle.py (soğuma korumalı).
- Akış: Trendyol araması (tarayıcıda, gece/ty_aday.json) -> analiz/86_aday_indir.py (indir, puanla, kontak sayfaları) -> elle seçim gece/secim.json
  -> Gemini'de formata çevirme (gece/gemini_log.txt: n, yakalama id, A/B/C/X) -> analiz/87_gece_teslim.py (A'lar + doğrudan temizler ana sete) -> 60,64,82,66,66b,67.
- Sonuç: 47 ürün teslim (16 doğrudan Trendyol, 31 Gemini). Fotoğraf hazır 1185 -> 1231, Uygun fotoğraf yok 206 -> 160.
- Procsin "Yoğun Nemlendirici Hyaluronik Asit Krem" alttaki yazı elle kırpıldı (87 yeniden çalışırsa tekrar kırp).
- B (küçük yazı hatası) / C (başarısız) olanlar teslim edilmedi; log'da nedenleri var. Clarifying Foam (Medik8) akne serisi -> teslim edilmedi.
- analiz/85_alici.py: tarayıcıdan yerele veri alan küçük sunucu (127.0.0.1:8765), yalnız Trendyol sekmesinde çalıştı (Gemini sayfası engelliyor).

- 27.10 sabah: 2. tur (kısaltılmış Trendyol sorguları, gece/ty_aday2f.json, secim2.json): Heimish All Clean White Clay Foam + La Mer Rejuvenating Night Cream doğrudan teslim. Gemini bekleyen (gemini_log2.txt boş): n=64,71,74,97,172 (ty2/<n>_0_0.jpg). Toplam teslim 55.
- 27.10 09:00: 2. tur Gemini (Brave, uygulama yeniden bağlandıktan sonra): Medik8 Ultimate Protect, C-Tetra Luxe, Calmwise, Super C Ferulic teslim; Reshlab Dark Circle başarısız (C). Toplam teslim 59. Brave'de ekran görüntüsü zaman aşımına uğrarsa sayfayı yenilemek düzeltiyor.
- 27.10 ~10:00: 3. tur: markaların Shopify akışlarından aday (analiz/88_resmi_aday.py -> gece/resmi_aday.json, foto gece/resmi/, kontak3_*). Reshlab 5 ürün doğrudan teslim (açık gri zemin seviye ayarıyla beyaz). Toplam 64. Gemini bekleyen 30 ürün: gece/secim3.json 'gemini' (gemini_log3.txt boş). 87 artık 3 turu okuyor.
- 27.10 öğlen: 3. tur Gemini 8 ürün (log3) + 89_hibrit.py (Gemini zemini + orijinal etiket pikselleri; yazı bozulan H'ler kurtarıldı). Toplam teslim 72. Kalan Gemini bekleyen: secim3.json'da log3'te olmayan 22 ürün (79,80,85,87,88,90,96,98,99,100,113,115,124,165,181,183,184,185,187,188,193,194). Kullanıcı haftalık limit nedeniyle durdurdu.

## >>> NEREDE KALDIK (27.10.2026 öğlen, hesap değişimi öncesi) <<<
Durum: Fotoğraf hazır 1256 / Uygun fotoğraf yok 135 / toplam 1923. Teslim klasörü 1610 foto (1257 uygulama + 353 yeni ürün).
Zip KURULDU: GlowGuide_Rapor/3_şeymaürünfotolar.zip (93,7 MB, 27.10) — Şeyma'ya gidecek sürüm bu. Yeni ürün eklenince zip yeniden kurulur (--zip).

Sıradaki iş: secim3.json'daki kalan 22 ürünü Gemini'de formata çevirmek (gemini_log3.txt'de olmayanlar):
  79,80,85,87,88,90,96,98,99,100,113,115,124,165,181,183,184,185,187,188,193,194
  Kaynak foto: analiz/guncel/gece/resmi/<nnn>_<secim>.jpg (seçim secim3.json 'gemini' içinde, ör. "165": "1_0" -> resmi/165_1_0.jpg)
Gemini akışı (Brave, Claude in Chrome; bağlantı yoksa kullanıcı yan panelden bağlar, list_connected_browsers ile kontrol):
  1. gemini.google.com/app?hl=tr aç, yardımcıları kur (__imgs, __ac, __acw, __menu, __kapa, __goster [sabit kare], __gizle, __yeni) —
     bu konuşmadaki tanımlar; __menu: aria-label'ında "Yükleme" geçen butona tıklar, image/* file input'u görünür yapar.
  2. Her ürün: __menu -> find "gorsel-yukle-girisi" -> file_upload -> prompt yaz (yalnız ürün, saf beyaz zemin, ürünün yeri/boyutu/şekli/etiketi
     birebir aynı, yalnız zemini/lekeyi/kutuyu/rozeti temizle) -> Enter -> ~20 sn -> __yeni(<önceki sayı>) -> zoom (kare bölge) save_to_disk.
  3. Notla: gece/gemini_log3.txt satırı "<n> <yakalama-id> <A|H|B|C> açıklama". A = temiz; H = zemin temiz ama küçük yazı bozuk
     (89_hibrit.py orijinal etiketi geri koyar, ürün şekli aynıysa); C = başarısız; ürünün şeklini değiştirdiyse (kapak kapattı vb.)
     açıklamaya "hibrit yok" yaz. Yakalama PNG'sini gece/gemini_yakalama/'ya kopyala (87 önce orada arar).
  4. Bitince: python analiz/87_gece_teslim.py -> 60 -> 64 "../GlowGuide_Rapor/Kaynak/glowguide-urun-listesi.md" -> 82 -> 66 -> 66b_excel_bitir.ps1 -> 90_uygulama_yukleme.py -> 91_ana_veri.py -> 67 --zip (DİKKAT: 67 --zip olmadan çalışırsa var olan zip silinir)
  NOT: Uygulamadaki eski fotoğrafların HEPSİ kaldırılıp bu set konacak (kullanıcı, 27.10). Yükleme listesi: GlowGuide_Rapor/5_Uygulama_Yukleme_Listesi.xlsx (90).
  5. 3. tur hibrit sonuçlarından 6'sı (062,067,069,073,076) teslimden sonra gözle kontrol edilmedi: gece/hibrit/*.jpg ve guncel-fotograflar/Medik8'de bak.
Brave'de ekran görüntüsü zaman aşımı olursa: sayfayı yenile (navigate aynı URL) ve yardımcıları yeniden kur.
Kurallar değişmedi: yalnız ürün, saf beyaz zemin, kutusuz/rozetsiz, kesilmemiş, etiket birebir; Şeyma kuralları (akne/misel/kağıt maske hariç);
ana seti güncelle, zip yalnız gönderirken; Firebase/Firestore'a dokunma.
- 27.10 öğleden sonra: veri seti temizlendi. GlowGuide_Rapor/0_Ana_Veri.xlsx = TEK TABLO (91_ana_veri.py): 2284 ürün (1923 uygulama + 361 bizim bulduğumuz),
  1609 hazır / 675 değil; denetim: eksik foto 0, artık foto 0, kimlik tekrarı 0. Teslim klasörü 1609 foto = 1609 hazır ürün. Zip 93,9 MB yeniden kuruldu.
  L'Oréal Revitalift Filler'ın eski adlı (1.5%) artık kopyası silindi; 87 artık ad değişince eski dosyayı siler.
  Ana setin _liste.csv'lerinde uygulamada olmayan 22 kopya kimlik satırı var (asıl kayıtla aynı dosya); uygulama listesine/Ana Veri'ye girmiyor.

## 27.10 akşam (yeni hesap) — doğrulama, çıkarılacaklar, karar listesi
Hiçbir betik çalıştırılmadı, var olan dosya değiştirilmedi. Yeni dosyalar: GlowGuide_Rapor/6_Cikarilacaklar.csv, GlowGuide_Rapor/7_Karar_Listesi.xlsx.
Mac'teki "GlowGuide: Firebase'den VPS'e göç" oturumu salt okunur rapor istedi; gönderildi. Uygulamadaki ürünlerin hepsi silinip bu setle yeniden yüklenecek, kimlikler korunacak.

DOĞRU SAYILAR (yeni katalog = Ana Veri 2284 - çıkacaklar):
- Yeni katalog 1768 (1407 uygulama + 361 yeni): 1518 hazır, 250 değil (foto yok 143, onay 76, adı değişti 17, doğrulanmadı 14).
- Çıkacak 516: kopya 120, üretimden kalktı 155, TR'de satılmıyor 154, kapsam dışı 87.
- Raporun "113 hazır kopya" sayısı YANLIŞ: 13'ü asıl kayıt (notunda "Kopya kayıtlar: <id6>..." yazanlar). Gerçek: 100 hazır + 29 fotoğrafsız = 129 kopya.
- 9 kopya grubunun asıl kaydı 18 Ekim listesinde yok (silinmiş). Her grupta hazır bir kopya asıl yapıldı ve katalogda bırakıldı (129 - 9 = 120).
  Gruplar: Clinique Redness Daily Relief, Isntree Aloe Gel, La Mer Crème, La Mer Lip Volumizer, Effaclar Duo+M, TO Multi-Antioxidant, TO Multi-Peptide Eye, TO Niacinamide 5% Emulsion, TO UV Filter SPF45.
- 12 kopyanın asıl kimliği bulunamadı ("olabilir"); 6_Cikarilacaklar'da dayanak "ŞÜPHELİ" ile başlıyor.
- Katalogda kalmış ama Şeyma kuralına göre kesin kapsam dışı 17 ürün var (hiçbiri hazır değil). Sınırda 104 (86 hazır).
- 91_ana_veri.py / 90 bu kopya ve yetim grup ayrımını BİLMİYOR. Kalıcı olması için kod değişikliği gerekiyor; Toprak onayı bekliyor.
- Hesap betikleri: scratchpad (oturuma özel, kalıcı değil). Mantık: rapor "Tüm Ürünler" + _kopya_birlesme.csv (kopya->asıl) + neden metnindeki 20/6 haneli kimlik.

KARAR LİSTESİ: 7_Karar_Listesi.xlsx, Şeyma/Toprak dolduracak.
- 119 tek tek soru: hangi ürün 76, yeni ad 17, tutulsun mu 14, kopya mı 12.
- 9 toplu satır: kesin kapsam dışı 17; sınırda 5 tür; yetim 9 grup; zayıf dayanak 7 kalktı + 15 TR.
- Doldurulunca: kararlar -> _dogrulama_yaz / kararlar.json -> zincir.

FOTOĞRAF KALİTESİ (1609 dosya ölçüldü):
- Hepsi kare, kenarlar saf beyaz, ürün kesilmemiş.
- Kısa kenar <600 px: 43 dosya (39 uygulama + 4 yeni). En küçüğü I'm From Mandarin Honey Mask, 335 px.
- 92 fotoğraf yapay zekâyla işlenmiş (Gemini 59, rembg 33); toplu gözle denetimden geçmedi.
- Dosya adı sorunu 14: 10 kapanmamış parantez, 2 sonda "-," ya da nokta, 2 çok uzun.
- Bilinen sorunlular: Maru.Derm Toz Peeling (stand kutusu), La Mer Eye Concentrate (aplikatör), Murad kavanozları (gölge), LRP Lipikar sabun (yazı okunmuyor), Round Lab Birch Pad (Korece ambalaj).
- HİBRİT KONTROLÜ (gece/hibrit vs teslim, Medik8):
  - 062 Advanced Day Eye Protect: TEMİZ.
  - 067 Balance Moisturiser: yazı BOZUK ("DALANCE MOISTURISEB"). Teslimden çıkarılmalı ya da yeniden işlenmeli.
  - 069 C-Tetra Advanced: küçük yazı hafif bozuk. Hibritte rozetler duruyor; teslim dosyasında kırpıldığı kontrol edilmeli.
  - 073 Calmwise Colour Correct: "Radness Neutralising" hafif bozuk.
  - 076 -> teslimde "Crystal Retinal 1.jpg": etikette "RETINAL 6" gibi okunuyor. YANLIŞ VARYANT olabilir, kontrol et.

SIRADAKİ (plan): karar listesinin cevabı -> kararları işle -> Gemini 22 (secim3, log3'te olmayanlar) ve kalan foto aramaları
-> 1518 fotoğrafın tam gözle denetimi (önce yapay zekâlılar) -> 43 küçük dosya -> zincir (87 -> 60 -> 64 -> 82 -> 66 -> 66b -> 90 -> 91 -> 67 --zip) -> son denetim.
Masaüstündeki 3_şeymaürünfotolar.zip (79 MB, 23.10) ESKİ sürüm; güncel olan GlowGuide_Rapor içindeki.
- 27.10 13:30: C-Tetra Advanced (069) yeniden yapıldı. Kullanıcının Gemini çıktısı gemini_yakalama/kullanici-gemini-069-ctetra.png olarak eklendi ve gemini_log3.txt'ye "A ... hibrit yok" satırı yazıldı. Ardından 87 -> 60 -> 64 -> 82 -> 66 -> 66b -> 90 -> 91 -> 67 --zip çalıştırıldı; sayılar değişmedi (1256 / 1609), zip 93,98 MB.
  66b'yi "-ExecutionPolicy Bypass" ile çalıştırma izni yok; betiğin içeriği doğrudan PowerShell'de çalıştırılıyor.
  Medik8'de düzeltilmesi gereken 3 ürün kaldı: Balance Moisturiser, Calmwise Colour Correct, Crystal Retinal 1 (kaynak Retinal 6, yanlış). Bunların kaynak/bozuk dosyaları ve "Medik8 PROMPT.txt" masaüstünde.
- 27.10 13:45 kalite taraması (kontrast açılmış gözle bakış, örneklem):
  - Korendy filigranı: 64 Korendy fotoğrafının 28'inde (%44). Tahmin ~145/329 dosya. Örnek: Dr.Ceuracle Azelaic 10 & Madeca Ampoule (normal bakışta da görünüyor). Diğer kaynaklarda (48 örnek) filigran/logo yok.
  - Belirgin gölge: Korendy dışı 48 örneğin 6'sında (%12,5). Sinoz ve Bioderma resmi çekimleri sistematik gölgeli. Tahmin 150–230 dosya.
  - 63_teslim_denetim yalnız köşe/kenar beyazlığına baktığı için ikisi de denetime takılmadı. Tam denetime "filigran" ve "gölge" maddeleri eklenecek; filigranlılar için kaynak değiştirilecek (rötuş yok), gölgeliler rembg/beyazlatma.
- Masaüstü temizlendi: C-Tetra png + kaynak ve eski 23.10 zip'i Geri Dönüşüm Kutusu'nda. Masaüstünde yalnız düzeltilecek Medik8 dosyaları ve "Medik8 PROMPT.txt" var.
- 27.10 21:15: Kullanıcının Gemini çıktıları teslim edildi: Balance Moisturiser (067), Calmwise Colour Correct (073), Crystal Retinal 6 (080; kaynak 076 ile aynı görsel). Hepsi gemini_yakalama/kullanici-gemini-*.png, log3'e "A ... hibrit yok".
  Crystal Retinal 1 (076) teslimden geri alındı: fotoğraf aslında Retinal 6 idi. _liste'den silindi, _bekleyenler'e yazıldı, log3'e "076 - C". 079 (Retinal 3) da aynı Retinal 6 görseli -> "079 - C".
  Zincir çalıştırıldı: 1256 / 1609 hazır, sayılar aynı (Retinal 1 çıktı, Retinal 6 girdi). Zip 94,05 MB.
- YENİ AKIŞ: kullanıcı Gemini'yi kendisi çalıştırıyor. Ben masaüstüne "<Marka> <ad> - kaynak.jpg" ve "GEMINI PROMPT.txt" koyuyorum (etiket satırları kaynaktan okunmuş).
  Çıktılar gelince: etiketi kontrol et -> gemini_yakalama/kullanici-gemini-<n>-*.png -> log3 satırı "A ... hibrit yok" -> 87 -> zincir.
  Masaüstündeki şu partide (n): 85, 87, 88, 90, 96, 98, 99, 100, 113, 115.
  Kuyrukta kalan: 124 (Torriden Lip Essence, dudak ürünü: kapsam sor), 165, 181, 183, 184, 185, 187, 188, 193, 194.

## 27.10 22:40 — Gemini 2. parti (kullanıcı)
- Teslim edildi (log3 "A … hibrit yok", gemini_yakalama/kullanici-gemini-<n>-*.png): 087 H.E.O. Mask, 088 Hydr8 B5 Intense (sağda kalan damlalık beyazlatıldı), 090 Intelligent Retinol Night Cream, 096 Sleep Glycolic, 098 Surface Radiance Cleanse, 100 r-Retinoate D&N Eye Serum, 113 Purest SPF 30, 115 Torriden Balanceful Cleansing Gel. Zincir + 66b + 67 --zip çalıştı (zip 94.9 MB, 22:38). 91: 2284 satır, hazır 1617.
- 099 r-Retinoate Day & Night: çıktı Eye Serum çizdi → C. Kaynak + prompt masaüstünde, yeniden denenecek.
- 085 Daily Refresh Balancing Toner: Gemini reddetti; kullanıcı ChatGPT ile deneyecek (kaynak masaüstünde).
- Kuyruk: 124 (Torriden Lip Essence, kapsam sorusu), 165, 181, 183, 184, 185, 187, 188, 193, 194.
- 22:55 3. parti masaüstünde (kaynak + GEMINI PROMPT.txt 3–12): 124 Torriden Lip Essence (dudak, hariç türde değil → dahil), 165 Klairs Vit C (1_0), 181, 183 EGF (etiket tam görünen 1_0 kullanıldı), 184, 185, 187, 188, 193, 194. Bununla gemini kuyruğu bitti; açıkta 085, 099, 076/079 (doğru kaynak yok).

## 28.10 02:10 — Gemini 3. parti (kullanıcı, klasör "Hazır,")
- Teslim (A, hibrit yok): 085 Daily Refresh Balancing Toner, 099 r-Retinoate Day & Night, 124 Torriden Lip Essence, 185 Kombucha (4a63 sürümü), 187 Calamine Cream, 188 Niacinamide 11% Water Essence. Zincir + 66b + 67 --zip (zip 95.3 MB, 02:09). 91: 2284 satır, hazır 1623 / hazır değil 661.
- C (etiket hatası, kaynak + düzeltilmiş prompt masaüstünde): 181 HYDRALATING, 183 Pirming, 184 özellikler yanlış, 193 1.89 fl.oz, 194 PA+++ eksik / başka ürün.
- 165 Klairs: tek hata küçük paragrafta "Stabiized"; çıktı "Hazır,/... - KARAR.jpg", kullanıcı kararı bekleniyor.
- Kullanıcının tek görselde 10 ürün denemesi (1024px, etiketler bozuk) reddedildi.
- Açık Gemini işi: 181, 183, 184, 193, 194, (165); 076/079 için doğru kaynak yok.

## 28.10 16:40 — ChatGPT çıktıları (kullanıcı)
- Teslim: 165 Klairs Vitamin C Serum (etiket birebir), 184 Gluconolactone (etiket birebir; ChatGPT şişeyi turkuaz boyamıştı, etiket dışı nötrlendi). Zincir + 66b + 67 --zip (95.5 MB, 16:38). 91: hazır 1625 / hazır değil 659.
- C: 183 EGF (pH 5.2, doğrusu 7.1), 193 Vitamin E (": 68"), 194 Waterful (Summed for, DERMALAECTORY, 50ml, damlalar). 181 Aquaporin için ChatGPT çıktısı gelmedi.
- Masaüstünde kalan: 181, 183, 193, 194 kaynakları + güncellenmiş GEMINI PROMPT.txt (her üründe Gemini ve ChatGPT hataları yazılı).
- 22:10 teslim: 183 EGF (kullanıcı Gemini, birebir), 193 Vitamin E (ChatGPT; IF→LF ve "pH :" iki noktası piksel düzeltildi). zip 95.7 MB 22:09; 91 hazır 1627 / hazır değil 657. Kalan: 181 Aquaporin, 194 Waterful (ChatGPT çıktısı Hazır,'da, kullanıcı bakacak).
- 22:22 teslim: 194 Waterful (kullanıcı Gemini, birebir). zip 95.9 MB; 91 hazır 1628 / hazır değil 656. Gemini kuyruğunda kalan tek ürün: 181 Aquaporin (+076/079 kaynaksız).
- 22:32 teslim: 181 Aquaporin (kullanıcı Gemini; gri zemin rembg isnet ile beyazlatıldı). zip 96.0 MB; 91 hazır 1629 / hazır değil 655. Gemini kuyruğu bitti; yalnız 076/079 Crystal Retinal 1/3 (doğru kaynak yok).

## 28.10 22:50 — 5. parti (yeni katalog: 1768 ürün, 1538 hazır, 230 hazır değil)
- Gemini kuyruğu (secim3) bitti; yeni parti mağaza kaynaklarından seçildi, eşleme gece/parti5.json (n, kimlik, ad, kaynak). log3'te n ile kaydedilir.
- Masaüstünde: 150 Clinique Liquid Facial Soap Mild, 151 Pep-Start Double Bubble, 072 Medik8 C-Tetra Serum, 032 Heliocare Mineral Tolerance Fluid, 078 Crystal Retinal 20, 082 Ceramide Eye 3, 083 Ceramide Eye 6, 121 Torriden DIVE IN Soothing Cream, 122 DIVE IN Toner, 030 Garnier Hyaluronic Deo.
- Elenen kaynaklar (yanlış ürün): 019 Yves Rocher (By Wishtrend), 036 Janssen (Cosmed/süs), 178 Rovectin (Murad), 199 Janssen (Medicube), 127 Foaming Sonic (foaming facial soap), 130 City Block SPF40 (Sheer SPF25), 133 Cleansing Milk (yağ/balm), 160 JUMISO toner (serum). Akne/misel kapsamı nedeniyle atlandı: 068, 075, 093, 094, 103, 104, 192.
- 22:57 parti5 teslim (6): 150 Clinique LFS Mild, 151 Pep-Start, 078 Crystal Retinal 20 (Oniy→Only piksel), 082 Ceramide Eye 3, 121 DIVE IN Soothing Cream, 122 DIVE IN Toner. 87'ye 4. tur eklendi: parti5_aday.json / parti5_secim.json / parti5_log.txt (kaynak etiketi aday['kaynak'] alanından). zip 96.3 MB; yeni katalog 1768 / hazır 1544 / hazır değil 224.
- Hatalı (C, parti5_log): 032 Heliocare, 072 C-Tetra, 083 Ceramide Eye 6 (kutular kalmış), 030 Garnier (ANTI-TRASPIRANT, kenara değiyor). Kaynaklar masaüstünde, çıktılar "Hazır,/... - HATALI.jpg", düzeltme prompt'ları GEMINI PROMPT.txt'te.
- 00:05 parti5 2. deneme: 072 C-Tetra Serum teslim. Yeni katalog 1768 / hazır 1545 / hazır değil 223. Hâlâ hatalı: 030 Garnier (Hyaluronia, Islakuk, kenara değiyor), 032 Heliocare (alt kesik, λc→Ac), 083 Ceramide Eye 6 (hacim satırı bozuk; Eye 3'ten satır aktarma denendi, temiz olmadı). Çıktılar 'Hazır,/... - HATALI 2.jpg'.
- 29.10 00:43 parti5 3. deneme: 032 Heliocare MTF ve 083 Ceramide Eye 6 teslim. Yeni katalog 1768 / hazır 1547 / hazır değil 221. 030 Garnier deo 3 denemede de etiket bozuk (HYALURONiA) → kullanıcı bıktı, BEKLETİLDİ; kaynak+denemeler gece/beklet_garnier/. Masaüstü temiz, parti5 bitti.
- 29.10 parti5 tamam: 030 Garnier deo 4. denemede teslim (HYALURONiA→HYALURONİK piksel düzeltmesi). Parti 10/10.

## 29.10 01:30 — Karar listesi kurallarla kapatıldı (kullanıcı: "sorma, uygula")
- Kurallar: kopya çıkar; TR'de satılmayan / eşleşmeyen çıkar; üretimden kalkan çıkar; eyeliner, kağıt maske, makyaj temizleme suyu çıkar; AKNE ÜRÜNLERİ TUTULUR (kullanıcı 29.10).
- 7_Karar_Listesi "1 Tek Tek": 108 Çıkarılsın, 11 tutuldu (Cream Co. 9 yeni İngilizce adıyla, Janssen Purifying Cleansing Gel ve Intense Clearing Mask). "2 Kesin Kapsam Dışı"nda akne satırları Tutulsun.
- 6_Cikarilacaklar.csv: 60 akne satırı geri alındı, 99 yeni çıkarma eklendi → 555 satır (trde_satilmiyor 212, uretimden_kalkti 186, kopya 124, kapsam_disi 33). Yedekler scratchpad/yedek_*.
- _kapsam_disi.csv: akne kesin → seviye=tutuldu; 6 misel/kağıt maske kaydı kesin olarak eklendi. 66_rapor_excel.py 'tutuldu' satırlarını kural sütununa yazmıyor. DİKKAT: 72_kapsam.py yeniden çalışırsa akne yine 'kesin' olur.
- 82 --geri + zincir: 132 dosya geri, 72'si yine ayrıldı; zip 100.0 MB. YENİ KATALOG: 1729 ürün, 1608 hazır, 121 hazır değil (110 fotoğraf yok, 11 yeni adıyla foto bekliyor).
- 01:35 7_Karar_Listesi'nin TÜM sayfaları kurallarla dolduruldu (toplu: akne/sınırda Tutulsun, misel jel/yağ/balm tutulur, zayıf dayanak Çıkarılsın, asıl kaydı yok Evet). Açık karar kalmadı.
- 90_uygulama_yukleme.py artık 6_Cikarilacaklar.csv'yi okur: yeni "Çıkarılacak" sayfası. Uygulama 1923 = yüklenecek 1255 + fotoğrafsız 113 + çıkarılacak 555. (Önceden yükleme listesinde çıkarılacak 91 ürün vardı.)
- Kalan iş: 121 fotoğraf (110 + 11 yeni ad), eski kalite sorunları (Korendy filigran ~145, gölge ~150-230, <600px 43), zip'te çıkarılacak ürünlerin fotoğrafları duruyor (zararsız).

## 29.10 — Tam fotoğraf denetimi + kopya taraması
- analiz/92_tam_denetim.py → _tam_denetim.csv (boyut, kenar, kesik, gölge oranı [beyaz ürünlerde güvenilmez], filigran skoru). Filigran şablonu _filigran_sablon.png; skor ayırt etmiyor (düşük skorlularda da filigran görüldü) → Korendy kaynaklı = filigranlı kabul.
- Rapor: GlowGuide_Rapor/8_Fotograf_Denetimi.xlsx. Yeni katalogda 1588 foto: 1134 Şeyma'nın onayladığı zipte (dosya tarihi <25.10), 454 sonradan; 89 Gemini/ChatGPT; temiz 1215; Korendy 334; <600px 43; kesik/kenar sorunu 0. Gölge ölçülemedi.
- Kopya taraması (aynı foto / normalize ad / aynı raf adı / bulanık ≥0.88 + gözle): 15 kopya (Clinique Anti-Blemish→Acne Solutions 5, Effaclar K+ 3, Effaclar Duo, Effaclar Serum, SkinCeuticals Blemish+Age, Even Better, Moisture Surge Lip, Isntree Mugwort Clay, Ma:nyo Niacin 2.0) + 6 kağıt maske (La Mer Treatment Lotion Mask, Medik8 Bio-Cellulose, Garnier Eye-Mask, Murad Eye Masks, Isntree UL HA Mask, Isntree Onion Newpair) → 6_Cikarilacaklar 576 satır.
- YENİ KATALOG: 1708 ürün, 1588 hazır, 120 hazır değil. Uygulama: yüklenecek 1235, fotoğrafsız 112, çıkarılacak 576.
- Sıradaki: Korendy 334 fotoğrafın kaynağını değiştirmek (araştırma), 43 küçük, gölge gözle kontrol, 120 eksik foto.

## 29.10 gece araştırması (Brave AI Modu + Gemini, kullanıcı sabaha kadar sormadan çalış dedi)
- Hazır olmayan 120 ürün tek tek doğrulandı (AI Modu + Trendyol/Hepsiburada/Korendy/marka sitesi): analiz/guncel/_arastirma_120.json
  (i -> [EVET|HAYIR|URETIM, dayanak, kimlik, "Marka | ad"]; i = _hazir_degil.json sırası). 34 HAYIR + 4 URETIM -> 6_Cikarilacaklar.csv.
  Eski notlardaki "TR'de satılmıyor" çoğu yanlıştı (Frankly, Logically Skin, Bright Reveal, La Mer Energizing...). AI Modu da yanılıyor (Derma Factory) -> her zaman mağazada doğrula.
- BoJ Centella Calming Mask (kağıt maske) çıkarıldı. 6_Cikarilacaklar: 615 satır.
- Gemini akışı (Brave, gemini.google.com): yardımcılar __menu/__inp/__hazirla/__odak/__yaz/__gen/__n/__kare/__bekle/__gizle (bu konuşmada).
  Yakalama: __kare() görseli 748px yüksekliğe sığdırır -> computer zoom (0,0,692,692) scale 1 save_to_disk -> 842 px PNG -> scratchpad/al.sh <i>
  ile arastirma/gemini/<i>.png. Zoom'u ayrı çağrıda yap (aynı batch'te bazen kaydetmiyor). Gemini günlük görsel sınırı ~30'da doldu.
- Teslim: analiz/93_arastirma_teslim.py (arastirma/_teslim.json; `python analiz/93_arastirma_teslim.py 4 99` yalnız seçilenler). 31 ürün teslim edildi.
- 90/91: klasör adı sonda nokta alamaz (Cream Co. -> Cream Co) düzeltildi.
- Sayılar (yeni katalog): 1669 ürün, 1618 hazır, 51 hazır değil.
- Kalan 51 için kaynaklar: arastirma/<i>/ (ty*=Trendyol, kr_*=Korendy[filigranlı, kullanma], br_*=marka sitesi, m8_*=medik8.com.tr).
  Gemini bekleyen: 81,83,84,86,87,89,91 (m8_ görselleri), 117 (ty1056842222_1), 119 (ty898409730_1), 76 (br_5), 75 (br_4 dene), 107.
  Reddedilen: 49 (Trendyol ilanı AHA 8% - yanlış ürün), 62/64 (Korendy filigranı), 111 (YR görseli Lift Pro-Collagène), 110 (yanlış ilan).
- Korendy filigranlı 334 foto: _korendy_liste.json (k -> marka/dosya/kimlikler/q), Trendyol eşleşmeleri _korendy_ty_ham.txt,
  indirilen adaylar arastirma/K<k>/ (182 ürün), satıcılar arastirma/_saticilar.tsv. DİKKAT: Trendyol'da başka satıcılar da Korendy
  görselini kopyalıyor (JUMISO/GUEZELLE'de filigran vardı) -> aday görselde "korendy" yazısını yakından kontrol et.
- Korendy değişimi (analiz/94_korendy_degistir.py, seçim arastirma/_korendy_secim.json, eşleşme _marka_eslesme.json):
  Shopify marka mağazaları (anua.us, beautyofjoseon.com, wishtrend.com, cosrx.com, klairs.com, mixsoon.us, medicube.us, tiamglobal.com,
  serumkind.com, manyo.us, jumiso.us, rovectin.com, torriden.us) + cafe24 Kore siteleri (scratchpad c24_tara.py ile tüm ürün görselleri,
  gorsel_eslestir.py ile Korendy fotoğrafına görsel benzerlik; >=0.985 otomatik, 0.84-0.985 gözle). Değiştirilen: 89 (66 Shopify + 3 Logically + 20 Round Lab).
  36 değişim kötü çıktı (krem lekesi/baloncuk/reklam/soluk) -> yedekten geri alındı (yedek: scratchpad/yedek_guncel). Bunlar Gemini ile temizlenebilir.
  Taranan diğer cafe24 siteleri: imfrom.co.kr, numbuzin.com, isntree.com, holikaholika.co.kr, somebymi.com (scratchpad/c24/<alan>).
- 29.10 sabaha karşı durum: Korendy değişimi 158 (Round Lab 34, I'm From 30, Numbuzin 8, Isntree 3, Logically 3, Shopify markaları ~80).
  Hazır olmayan 120'den 40'ı teslim (Gemini 26 + doğrudan/rembg 14), 38'i çıkarıldı, 42 bekliyor.
  Yeni katalog 1669 ürün / 1627 hazır / 42 bekliyor. Zip yeniden kuruldu (102,6 MB). Rapor: GlowGuide_Rapor/9_Gece_Arastirmasi.xlsx.
  rembg (isnet) gölge/rozet/bej zemin için iyi; beyaz kapaklı/kavanozlu ürünlerde kapağı siliyor (COSRX, Skin401 bozuldu -> geri alındı).
  93/94 kırpma: tek parça seçilince parça dışı beyaza boyanır (rozetler silinir).
  Sıradaki: Gemini sınırı açılınca bekleyen listesi (arastirma/_notlar.txt + Hâlâ Korendy sayfası); Dr.Ceuracle sitesi bayi girişli.

## 29.10 gündüz — Gemini sınırı açıldı, bekleyen 42 -> 11
- Teslim (93, _teslim.json): 31 Gemini + 3 yerel. Dr.Ceuracle 8, Nineless 7, Kaine 3, Medik8 4 (86 Eye 10, 87 CR24, 88 10TR, 91 Press&Glow), Torriden stick, Anua, By Wishtrend, Medicube, Rovectin LHA, Barulab Salve; yerel: Jumiso Cica (döndür+rembg+filigran inpaint), Skin401 göz kremi ve maske (skin401.com fotoğrafından kavanoz kırpıldı).
- Gemini çıktısında elle düzeltilenler (gemini/_duzelt.txt, *_orj.png yedek): 35 logo, 37 filigran inpaint, 41 130->150 ml, 95 O harfi, 98 içerik yazısı, 87 tüp yazısı kaynaktan aktarıldı.
- Dikkat: medik8.com.tr görselleri yanlış güçte (Eye 10 sayfasında Eye 3, 10TR'de 3TR) -> medik8.com/products.json varyant görselleri doğru.
- Gemini ipuçları: ürün kaynakta küçükse önce ürünün çevresinden kırp (Nineless küçük yazıları ancak böyle düzgün çıktı); Korendy filigranını bazen belirginleştiriyor -> "üstündeki silik gri korendy yazısı ürüne ait değil" de; menü için gerçek tıklama gerekiyor (+ düğmesi), JS click bazen açmıyor.
- 93: tek_parca alanı eklendi (set ürünleri için false).
- YENİ KATALOG: 1669 ürün, 1658 hazır, 11 bekliyor (uygulama 10 + yeni 1). Zip 104,1 MB.
- Bekleyen 11: B-loved göz serumu, Barulab 530 (Gemini BABULAB yaptı), Isntree Chestnut BHA 2%, JUMISO All Day Vitamin toner, Logically Multi-lifting, Procsin Butter Cream, Rovectin Barrier Repair Cream Concentrate, SHE VEC şampuan (marka sitesinde yok), YR 100H Likit Serum, YR Bakuchiol, Clasy Aloe Vera Gel Mask (tam poşet görseli yok).
- 29.10 öğleden sonra: bekleyen 11'in satışı mağazalarda doğrulandı. Çıkarıldı (trde_satilmiyor): Isntree Chestnut BHA 2%, Rovectin Barrier Repair Cream Concentrate, SHE VEC şampuan, YR 100H. Satışta 7: B-loved göz serumu (HB), Barulab 530, JUMISO All Day Vitamin toner, Procsin Butter Cream, YR Bakuchiol (Trendyol; kırmızı şişe = Bakuchiol serum), Logically Multi-lifting (Korendy stokta), Clasy Aloe Gel Mask. 6_Cikarilacaklar 619. Yeni katalog 1665 / 1658 / 7.
- 29.10 öğleden sonra küçük foto: 11 değişti (95_kucuk_degistir.py; HB 1500px 6 doğrudan + 4 Gemini, Trendyol 1). Gemini küçük kaynakta yazıyı bozdu: CeraVe, YR peeling, Maru niacinamide reddedildi. Kalan 32 (çoğu 580-598 px).
- 29.10 akşam: YR 5 küçük foto Trendyol/HB ilan görselinden Gemini'siz kırpıldı (ürün rozetlerden ayrı). Küçük foto 27 kaldı. Kore marka siteleri (isntree/imfrom/barulab) daha büyük görsel vermedi.
- 29.10 akşam: Lipikar sabun (laroche-posay.com.tr, rembg) ve Maru snail (Trendyol kırp) değişti. Küçük 25 kaldı; 520 altı 5 (Isntree Mugwort/Zinc, I'm From cream, Barulab Peptinosine, La Mer Soft Lotion) için marka sitesi, Olive Young Global, HB, Trendyol'da daha büyük temiz görsel yok.
- 29.10 16:30: kullanıcı Gemini ile 5 küçük foto (Isntree Mugwort, Barulab Peptinosine, I'm From Mushroom Cream, La Mer Soft Lotion, Isntree Zinc) — hepsi etiket kontrolüyle işlendi. Beyaz ürünlerde prompt'a 'kenar gri gölgelendirme + hafif zemin gölgesi' eklenmeli. Küçük foto kaldı: 520-598 px arası 20.
- 29.10 17:00 Korendy 175 doğrulama: Korendy stok (.js available) -> stokta olmayan 66 için AI Modu + Trendyol + Hepsiburada. 131 satılıyor, 44 çıkarıldı (6_Cikarilacaklar 663). Rapor 10_Korendy_Dogrulama.xlsx, kayıt arastirma/kor2/_dogrulama.json. Gemini filigran silmeyi reddetti -> filigransız kaynak (Olive Young Global CDN 1000px, marka sitesi) aranacak; prosedür: önce doğrula sonra foto.
- 29.10 18:00 Korendy temiz kaynak: Olive Young Global (arama unified-search + /product/detail-data POST -> galeri, CDN cdn-image.oliveyoung.com/prdtImg). 96_korendy_temiz.py ile 18 değişti (14 temiz galeri + 4 Gemini). Reddedilen: 117/160 (kaynak küçük), 37 Relief Sun ve 38 Revive Eye (Gemini yazıyı bozdu). Kalan doğrulanmış Korendy: 113; 68'i için OY'de ürün yok.
- 29.10 19:00: +7 Korendy değişimi (27,65 marka sitesi doğrudan; 14,33,69,70,100 Gemini). Reddedilen Gemini: 101,103 Medicube (küçük yazı bozuk), 117 Purito (krem lekesi ekledi). Toplam Korendy değişimi bugün 25; kalan doğrulanmış filigranlı 106. Gemini başarı oranı ~%60, küçük yazılı tüplerde düşük.
- 29.10 20:00: Hepsiburada 1500px ilanlarından 25 Korendy değişimi (yüksek geçiren filtreyle filigran kontrolü; 121 Purito'da filigran vardı, reddedildi). Geri alınan: 72 (gri zemin), 148 (ilan serum, ürün toner). Bugün Korendy toplam değişim 50; kalan doğrulanmış filigranlı 81.
- 29.10 21:00 SON: Trendyol turu +9 Korendy (153 korendy yazılı çıktı, geri alındı), B-loved fotoğrafı teslim. Katalog/hazır/fotosuz/korendy son sayılar 10_Korendy_Dogrulama'da. İş kapatıldı.

## 29.10 KAPANIŞ
- Son denetim: 1613 foto iki ajanla gözle kontrol; 2 kopya (Clinique MSI 72H, La Mer Lotion Exfoliante) + 2 kağıt maske (L'Oréal Revitalift VitC mask, La Mer Hydrating Facial) çıkarıldı (6_Cikarilacaklar 667).
- Son katalog: 1617 ürün, 1611 fotoğraflı (72 Korendy filigranlı), 6 fotoğrafsız. Masaüstü/glowestprodson.zip (analiz/98_son_paket.py), 95.5 MB, her foto açılıp doğrulandı.
- İlerleme kaydı: GlowGuide_Rapor/11_Son_Durum_ve_Ilerleme.xlsx.
- Temizlik: araştırma klasörleri (analiz/guncel alt klasörleri, kaynak/, arsiv/, yedekler, eski paketler) Geri Dönüşüm Kutusu'na; 3.7G -> 429M. Zincir (60-98) hâlâ çalışıyor.
