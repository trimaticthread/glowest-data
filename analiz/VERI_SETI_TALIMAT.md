# GlowGuide veri seti 2026-11 — ajan talimatı (tüm ajanlar bunu uygular)

Amaç: GlowGuide'daki her ürünün sayfasında gösterilecek bilgilerin gerçeğini toplamak. Uygulama "etki profili", "akne riski",
"içerik analizi" ve "ikizini bul" ekranlarını İÇERİK LİSTESİNDEN (INCI) hesaplıyor; en kritik alan eksiksiz ve sırası doğru `inci`.

Klasör: `C:/Users/Trimatic/Desktop/GlowGuide_Rapor/veri-seti-2026-11/`
- `is_sirasi.csv` — sira, asama, kimlik, grup, marka, katalog_adi, foto (foto yolu bu klasöre göre: `_girdi/...jpg`)
- `kayit/urun/<kimlik>.json`, `kayit/marka/<marka>.json` — tek doğru kayıt yeri. Yalnız kaydetme betiğiyle yazılır.
- Var olan hiçbir dosyayı silme, elle düzenleme. `_girdi/` salt okunur.

## Değişmez kurallar
1. Yalnız AÇTIĞIN sayfada gördüğünü yaz. Hafızadan, tahminle, benzer üründen doldurma. Bulamazsan `BULUNAMADI`.
2. Kaynak sırası: (a) markanın resmi sitesi, Türkiye sitesi varsa önce o; (b) resmi TR satıcısı: Gratis, Watsons, Rossmann,
   eczane siteleri (Dermoeczanem, Eczane Kozmetik...), Trendyol/Hepsiburada'daki RESMİ marka mağazası, Sephora TR, Boyner;
   (c) yalnız `inci` için incidecoder.com ya da skinsort.com.
3. Doğru ürün mü: marka, ad, hacim, SPF ve ambalaj (setteki fotoğraf; `Read` aracıyla aç) tutmalı. Tutmuyorsa alanları
   doldurma; gördüğünü `not`'a yaz.
4. `iddialar`, `kullanim`, `uyarilar`: Türkçe, kısa maddeler, KENDİ cümlenle. Sayfadan kopyalama, abartma, tıbbi iddia ekleme.
5. Siteye giriş yapma; hesap açma, satın alma, form gönderme yok. Çerez bandında yalnız zorunlular / reddet.
6. Google AI Modu (`https://www.google.com/search?udm=50&hl=tr&q=...`) ve Gemini yalnız YOL BULMAK içindir (ürün üretimden
   kalktı mı, adı değişti mi, TR'de nerede satılıyor, resmi sayfanın adresi). Oradaki cevap veri DEĞİLDİR: her alanı
   açtığın asıl sayfadan doğrula. "Üretimden kalktı / Türkiye'de yok" demek için de markanın sitesinde ve en az bir TR
   satıcısında ürünün olmadığını kendin gör; dayanağı `not`'a yaz.

## Tarayıcı (Claude in Chrome = kullanıcının Brave'i; başka ajanlar da aynı anda çalışıyor)
- Araçları `ToolSearch` ile yükle: `select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__get_page_text,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__find,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__tabs_close_mcp`
- Önce `tabs_context_mcp`, sonra `tabs_create_mcp` ile KENDİ sekmeni aç; her çağrıda yalnız kendi `tabId`'ni kullan.
  Başka sekmeye dokunma, kapatma. İş bitince kendi sekmeni kapat.
- Okuma: `navigate` + `get_page_text`. Gizli bölmeler (içerik listesi açılır pencerede vb.) için `javascript_tool` ile DOM'dan
  metin çek; aynı siteye `fetch()` ile arama sayfası çekmek serbest. Tıklamayı en aza indir.
- İçerik listesi yalnız GÖRSEL olarak varsa (ör. bioderma.com.tr'de COMPOSITION_*.jpg): görseli kendi sekmende aç ve
  `computer` zoom ile oku; her harfinden emin değilsen sıradaki kaynağa geç (yanlış INCI, hiç olmamasından kötü).
- Trendyol arama: `https://www.trendyol.com/sr?q=...`; Hepsiburada: `https://www.hepsiburada.com/ara?q=...`.

## Alanlar — urun (hepsi metin; boş bırakılabilir ama uydurulamaz)
kimlik | marka | katalog_adi | guncel_ad | durum | resmi_url | kategori | alt_tur | hacim | cilt_tipi | inci | inci_url |
ana_icerikler | iddialar | kullanim | uyarilar | fiyat_tl | fiyat_satici | fiyat_url | barkod | erisim_tarihi | not
- kimlik, marka, katalog_adi: `is_sirasi.csv`'den AYNEN.
- durum: SATISTA / ADI_DEGISTI (yeni ad `guncel_ad`'a) / URETIMDEN_KALKTI / TURKIYEDE_YOK / BULUNAMADI
- guncel_ad: resmi sayfadaki bugünkü tam ad (SATISTA'da da doldur).
- kategori (tek değer): sunscreen, cleanser, toner, serum, moisturizer, peeling, mask, other
  (ampul/esans → serum; krem/jel krem/losyon/göz kremi → moisturizer; misel/yağ/köpük temizleyici → cleanser;
  AHA/BHA peeling, eksfoliyan → peeling; yüz maskesi/gece maskesi → mask; dudak, vücut, spot, stick vb. → other)
- alt_tur: kısa Türkçe (ör. kil maskesi, kimyasal güneş kremi, köpük temizleyici, nemlendirici jel krem)
- hacim: ambalajdaki gibi (ör. 50 ml, 2x30 g).  cilt_tipi: markanın yazdığı gibi.
- inci: TAM liste, sırası korunur, virgül+boşlukla ayrılır, kelimeler değiştirilmez (yazım ve büyük/küçük harf kaynaktaki
  gibi). Türkiye ambalajı/TR sitesi varsa o. `inci_url`: listeyi gördüğün sayfa (zorunlu).
- ana_icerikler: markanın öne çıkardığı içerikler, virgülle.
- iddialar (2–4 madde), kullanim (süre/sıklık/nasıl), uyarilar (markanın yazdığı): her madde ayrı satır, "- " ile başlar.
  JSON'da liste olarak verebilirsin.
- fiyat_tl: Türkiye'deki İNDİRİMSİZ liste fiyatı, yalnız sayı (ör. 649.90). Yalnız indirimli fiyat görünüyorsa onu yaz ve
  `not`'a "fiyat indirimli". fiyat_satici: site adı; fiyat_url zorunlu.
- barkod: sayfada görünürse (EAN/GTIN; JSON-LD `gtin13` da sayılır).
- erisim_tarihi: YYYY-MM-DD.  not: kaynakla ilgili önemli her şey (farklı hacim, eski ambalaj, neden bulunamadı...).

## Alanlar — marka
marka | vegan | vegan_kaynak | hayvan_deneyi | hayvan_deneyi_kaynak | cin_satis | cin_kaynak | erisim_tarihi | not
- vegan: TUM_URUNLER / BAZI_URUNLER / HAYIR / BULUNAMADI
- hayvan_deneyi: YOK_SERTIFIKALI (Leaping Bunny ya da PETA listesinde) / YOK_BEYAN (marka beyanı) / VAR / BULUNAMADI
- cin_satis (Çin'de satılıyor mu): EVET / HAYIR / BULUNAMADI. Kaynak: markanın Çin sitesi, Tmall resmi mağazası, marka
  açıklaması. (Çin'de satış = o dönem zorunlu hayvan testi tartışması; tarihli bilgi ise not'a yaz.)
- Kaynaklar: leapingbunny.org, crueltyfree.peta.org, markanın resmi sitesi (SSS, Hakkımızda), vegansociety.com
- "Revolution" ve "Skinologist" Cosmed'in serileri: Cosmed olarak araştır, kendi adlarıyla kaydet, not'a "Cosmed serisi".
- "Cream Co" ve "Cream Co." aynı marka: ikisine de aynı bilgiyi yaz.
- Her `*_kaynak` alanı açtığın sayfanın URL'si (birden çoksa ` | ` ile).

## Kaydetme (her ürün bittiği ANDA; toplu bekletme yok)
1. Kaydı UTF-8 JSON olarak `veri-seti-2026-11/_tmp/<ajan-adı>/<kimlik>.json`'a yaz (Write aracı).
2. `python C:/Users/Trimatic/Desktop/glowestguide/analiz/100_kaydet.py urun <dosya>` (marka için `marka`).
   Çıktı `OK` olmalı. `HATA` gelirse düzelt, tekrar çalıştır. `ATLANDI` = kayıt zaten var, dokunma.
   `--guncelle` yalnız kendi yazdığın kaydı düzeltmek için.
3. `101_veri_seti_derle.py`'yi ÇALIŞTIRMA (koordinatör çalıştırır).

## İlerleme
- Sana verilen markaları verilen sırayla, MARKA MARKA işle; bir markanın tüm ürünleri bitmeden diğerine geçme.
  Markanın sitesini bir kez aç, ürün listesini çıkar, ürünleri `is_sirasi.csv` sırasıyla işle.
- Başlamadan `kayit/urun/`'da kaydı olan kimlikleri atla (yarıda kalan işten devam).
- Bitirince kısa rapor: marka başına işlenen, SATISTA / ADI_DEGISTI / URETIMDEN_KALKTI / TURKIYEDE_YOK / BULUNAMADI,
  inci bulunamayan sayısı ve emin olmadığın kimlikler.
