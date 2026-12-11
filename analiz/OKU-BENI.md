# Fotoğraf sistemi

Katalogdaki 1.966 ürün için kopya tespiti + fotoğraf kaynağı eşleştirmesi.
Hepsi çevrimdışı çalışır, tek istisna kaynak indirme adımı.

## Sıra

```
python analiz/1_duplicate.py        kopya kayıtları bulur
python analiz/3_kaynak_indir.py     yeni kaynak indirir   (internet ister)
python analiz/2_foto.py             aday fotoğrafları eşleştirir
python analiz/4_html.py             paneli besleyen veriyi üretir
```

Panel `foto-paneli.html`. Çift tıkla aç — fotoğraflar orada görünür.

## Yeni kaynak eklemek

Sistem `kaynak/` klasörüne bakar. Oraya bir dosya at, `2_foto.py` onu görür.
Dosya adı kaynağın adı olur.

- `kaynak/xyz.xml` — site haritası. İçinde `<image:loc>` varsa fotoğraf hazır gelir.
- `kaynak/xyz.jsonl` — Shopify `products.json` dökümü. Her satır bir sayfa.

İndirmek için:

```
python analiz/3_kaynak_indir.py                    listedeki hepsini dene
python analiz/3_kaynak_indir.py clinique theordinary   sadece ikisi
python analiz/3_kaynak_indir.py --auto https://falanca.com  falanca
```

`--auto` önce `/products.json` (Shopify) dener, olmazsa `/sitemap.xml`.
Kayıtlı adresler `MARKA ÖZETİ.csv`'deki "Nereye bakılır" sütunundan geldi.

## Eşleştirme kuralları

Yanlış ürüne yanlış fotoğraf gitmesin diye her aday şu kapılardan geçer.
Biri bile tutmazsa eşleşme kurulmaz:

1. Marka iki tarafta da geçmeli
2. `kit / set / trial / mini` gibi ayırıcılar birebir aynı olmalı
3. Ürün tipi tutmalı — krem ≠ tonik ≠ serum ≠ temizleyici ≠ güneş
4. Yüzde ve SPF tutmalı (%8 AHA ile %5 AHA ayrı ürün)
5. Bir fotoğraf tek ürüne — istisnası yalnızca aynı kopya grubundaki kayıtlar
6. Varyant kavramları tutmalı — gündüz/gece, göz, hafif/zengin, erkek/çocuk.
   Diller arası çalışır: `day` ile `gündüz` aynı sayılır, `night` ile eşleşmez.
7. Ürünün en nadir kelimesi (içerik veya seri adı) kaynakta yoksa eşleşme yok.
   `Pear Soothing Pad` ile `Beet Refresh Pad` bu kural sayesinde ayrıldı.

Puan, kelimelerin nadirliğine göre ağırlıklandırılır (IDF): `pear` belirleyici,
`cream` değil. Sonuç üç kademede çıkar — YÜKSEK, ORTA, DÜŞÜK. DÜŞÜK insan
gözü ister, panelde onay/ret düğmeleri onun için var.

## Dosyalar

| Dosya | Ne yapar |
|---|---|
| `ortak.py` | Normalizasyon, Türkçe katlama, ürün tipi sözlüğü |
| `sozluk.py` | İngilizce ↔ Türkçe köprü. Gratis Türkçe yazıyor, katalog İngilizce |
| `1_duplicate.py` | Kopya tespiti → `kopyalar.csv` |
| `2_foto.py` | Eşleştirme → `yeni_fotograflar.csv` |
| `3_kaynak_indir.py` | Kaynak indirici |
| `4_html.py` | Panel verisi → `veri.json` |
| `sablon.html` | Panelin şablonu. Veri `__VERI__` yerine gömülür |

## Kopya kademeleri

- **A** — ad birebir aynı, yalnızca noktalama/boşluk farkı. Güvenle birleştirilir.
- **B** — fark yalnızca marka öneki, boyut veya `(Discontinued)` gibi bir not.
- **C** — yazım hatası. `Green Trea` / `Green Tea` gibi.

Varyant farkı olan hiçbir çift kopya sayılmaz: `Crystal Retinal 3` ile
`Crystal Retinal 10`, `Clarifying Lotion 1` ile `4`, `(Dry Skin)` ile
`(Oily Combination Skin)` ayrı ürün olarak kalır.

## Firebase adresleri

Katalogdaki 1.883 adres `firebasestorage` üzerinde ve fatura hesabı kapalı
olduğu için ölü. Adresler `token=` değerleri taşıyor — bunlar kalıcı
public-read anahtarları. Hesap açılırsa geri gelirler; bu klasörü paylaşırken
aklında olsun.
