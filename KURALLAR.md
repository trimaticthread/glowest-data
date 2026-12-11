# Çalışma kuralları

## 1. Panel checkpoint'tir

Her değişiklikten sonra:

```bash
python guncelle.py
```

Bütün zinciri sırayla işletir ve `foto-paneli.html`'i yeniden kurar. Panel her
zaman en son durumu gösterir — ara adımların çıktısına bakmaya gerek yok.
Sonra panel yeniden yayınlanır, bağlantı değişmez.

`--hizli` indirme ve adres doğrulamayı atlar; yalnız yeniden kurar.

## 2. Kaynak sırası

Bir ürün için birden fazla aday varsa **düşük katman kazanır**.

| Katman | Ne | Kaynaklar |
|---|---|---|
| **1** | Markanın kendi sitesi | medik8, murad, cosmed, thepurestsolutions, bioderma, laroche-posay, avene, garnier, loreal-paris |
| **2** | Kozmetik ve eczane zincirleri | Korendy, Gratis, Sevil, cosmetica, dermoeczanem, narecza, dermokozmetika, dermolist, eczanemix, dermomarket, cilthastaliklari, estenove, StyleKorean, Sephora TR, bonherre |
| **3** | Pazaryerleri | Trendyol, Beymen |

Katman `kaynak/kaynaklar.json` içinde tanımlı. Yeni kaynak eklerken katmanını
da yaz, yoksa 2 sayılır.

**Bu listenin dışına çıkılmaz.** Arama motoru (Google, Bing, DuckDuckGo)
kullanılmaz — zaten bu ortamdan erişilemiyor, ayrıca sonuçları reklam ve
alakasız sayfa taşıyor.

Denenip erişilemeyenler: Amazon TR (503), Hepsiburada (403), Watsons (403),
Rossmann (site haritası yok), clinique.com.tr (403), cremedelamer.com.tr (403).

## 3. Bir fotoğrafın eklenme şartı

**O ürün olduğundan eminsek ekleriz.** Fotoğrafın hangi mağazadan geldiği,
arka planı, çekim açısı önemli değil — ürün doğruysa yeter.

Emin olma sırası:

1. **Makine kapıları** — marka, ürün tipi, yüzde, SPF, varyant kavramları
   (göz/gece/gündüz/stick/çocuk), vücut bölgesi, makyaj-parfüm elemesi,
   ürünün en nadir kelimesi kaynakta geçmeli
2. **Adres doğrulama** — adres açılıyor mu, gerçekten görsel mi, bozuk değil mi
3. **Gözle kontrol** — kontrol sayfalarında fotoğraf ürüne ait mi
4. **Mağazalar arası çapraz kontrol** — aynı ürünü başka mağazada bulup
   görselleri algısal parmak iziyle karşılaştırma

Bir fotoğraf yalnızca bir ürüne atanır. İstisnası: aynı kopya grubundaki
kayıtlar (onlar zaten aynı ürün).

## 4. Reddedilenler kalıcıdır

Gözle bakılıp elenen eşleşmeler `analiz/red_listesi.json` içinde tutulur ve
her çalıştırmada havuzdan çıkarılır. İki tur üst üste yanlış çıkan ürün
`analiz/vazgecilenler.json`'a girer, ona artık aday aranmaz — üçüncü aday
her seferinde daha kötü çıkıyor.

## 5. Kopya kayıtlar

Her gruptan bir kayıt tutulur. Kalan rastgele seçilmez:
fotoğrafı çalışan > adayı olan > detayı olan > adı en eksiksiz olan.
Silinenin fotoğrafı varsa kalana taşınır. Silme listesi
`analiz/silinecekler.csv`.

Farklı güç, farklı SPF, farklı varyant taşıyanlar kopya sayılmaz
(Crystal Retinal 3 ile 10 ayrı üründür).

## 6. Firestore'a yazma

Hiçbir şey otomatik yazılmaz ve silinmez. Panelden onaylanan liste ve
`silinecekler.csv` hazırlanır, yazma işini sen onaylarsın.
