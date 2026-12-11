# Veri seti 2026-11 — "Türkiye'de yok / bulunamadı" yeniden kontrolü (31.10.2026)

Önce `analiz/VERI_SETI_TALIMAT.md`'yi baştan sona oku; oradaki kuralların hepsi geçerli. Bu dosya yalnız farkları anlatır.

## Neden
İlk turda bu ürünlere "TURKIYEDE_YOK" ya da "BULUNAMADI" dendi. Kullanıcı bunların çoğunun Türkiye'de Trendyol ve başka
pazaryerlerinde satıldığını söylüyor: araştırma yetersiz kalmış.

## Yeni kural (kullanıcı kararı)
Ürün Türkiye'de HERHANGİ bir satıcıda satılıyorsa `SATISTA` (adı değiştiyse `ADI_DEGISTI`). Resmi satıcı şartı YOK.
Sayılan yerler: markanın TR sitesi, Trendyol (her satıcı), Hepsiburada, Amazon.com.tr, N11, Pazarama, Gratis, Watsons,
Rossmann, eczane siteleri, Sephora TR, Boyner, Beymen, Korendy, Kore kozmetik dükkanları (ör. koreankozmetik, skinlab vb.).
Yurt dışından gönderim yapan ama TR sitesinde TL fiyatla listelenen ürün de sayılır; ilan geçici olarak "tükendi" ise yine
SATISTA, `not`'a "stokta yok" yaz.

## Her ürün için
1. Listen: `veri-seti-2026-11/_tmp/<ajan-adı>/liste.csv`. Mevcut kaydı `kayit/urun/<kimlik>.json`'dan oku (ilk turun notu
   ipucu verir). Ürün fotoğrafını (`foto` sütunu, `veri-seti-2026-11/`'e göre) Read ile aç: doğru ürünü tanımak için.
2. En az şunlarda ara: Trendyol (`https://www.trendyol.com/sr?q=...`), Hepsiburada (`https://www.hepsiburada.com/ara?q=...`),
   Korendy, Google (`https://www.google.com/search?q=...&gl=tr&hl=tr`) ve markanın TR sitesi. İngilizce ve Türkçe adla,
   ayrıca kısa adla (ör. yalnız seri adı) dene. Google AI Modu yol bulmak için serbest; CAPTCHA çıkarsa geç, çözme.
3. Bulduysan: doğru ürün olduğunu doğrula (marka, ad, hacim, SPF, ambalaj). Sonra kaydı TAM doldur: durum, guncel_ad,
   resmi_url (yoksa boş), kategori, alt_tur, hacim, cilt_tipi, inci + inci_url, ana_icerikler, iddialar, kullanim,
   uyarilar, fiyat_tl + fiyat_satici + fiyat_url, barkod. INCI için satıcı sayfası, markanın global sitesi, sonra
   incidecoder/skinsort. `not`'a: "Yeniden kontrol 31.10: <satıcı> sayfasında satışta bulundu (<url>)." + varsa eski not.
4. Hiçbir yerde yoksa: durum aynen kalır; `not`'a "Yeniden kontrol 31.10: aranan yerler: ... — bulunamadı." ekle
   (eski notu silme). Üretimden kalktığını markanın sitesinde açıkça gördüysen `URETIMDEN_KALKTI` yapabilirsin, dayanağı not'a.
5. Kaydet: `_tmp/<ajan-adı>/<kimlik>.json` yaz, sonra
   `python C:/Users/Trimatic/Desktop/glowestguide/analiz/100_kaydet.py urun <dosya> --guncelle` (bu turda --guncelle zorunlu;
   eski sürüm otomatik arşivlenir). Çıktı `OK` olmalı. Yalnız listendeki kimliklere dokun.
6. Betik ve geçici dosyaları YALNIZ kendi `_tmp/<ajan-adı>/` klasörüne yaz. 101_veri_seti_derle.py'yi çalıştırma.

## 2. tur (31.10 öğleden sonra): TURKIYEDE_YOK + URETIMDEN_KALKTI, ajanlar yk6–yk10
Kullanıcı: "Markette satılıyorsa olur; üretilmesi gerekmez, Türkiye'de satılıyor mu ona bak. Fotoğrafları buradan aldık."
- Marka ürünü üretimden kaldırmış olsa bile Türkiye'de bir satıcıda AKTİF ilanı varsa (fiyatlı sayfa; stokta yok olsa da)
  → `SATISTA` (ad değişmişse `ADI_DEGISTI`). `not`'a "markada üretimden kalkmış görünüyor, TR'de <satıcı>'da satışta" yaz.
- `liste.csv`'de `foto_kaynagi` sütunu var: fotoğraf o siteden alındı. İLK ORAYA bak (ör. "Sevil Parfümeri" → sevil.com.tr,
  Gratis, Trendyol, Hepsiburada, Dermoeczanem, Dermokozmetika, Dermolist). "Markanın resmi sitesi" yazıyorsa markanın TR
  sitesine ve global sitesine bak.
- Ayrıca: Sevil, Boyner, Beymen, Sephora TR, Trendyol, Hepsiburada, Amazon TR, N11, Pazarama, Akakçe, Cimri, Korendy,
  eczane siteleri (Dermoeczanem, Eczanemarkt, Dermokozmetika, Dermolist, Eczane Kozmetik), SweetCare TR.
- Ölü ilan (sayfa açılmıyor / "ürün bulunamadı" / yalnız Akakçe'de yıllar önceki fiyat) satış sayılmaz.
- Hiçbir yerde aktif ilan yoksa durum kalır; aranan yerlerin listesini `not`'a ekle.

## Bitince rapor
Marka başına: kontrol edilen, SATISTA'ya dönen, ADI_DEGISTI, hâlâ TURKIYEDE_YOK, URETIMDEN_KALKTI, INCI bulunamayan;
emin olmadığın kimlikler ve nedeni. Sekmeni kapat.
