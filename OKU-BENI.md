> **Güncel durum (23 Ekim 2026):** Rapor, fotoğraf paketi ve ürün listesi masaüstündeki **GlowGuide_Rapor** klasöründe. Aşağıdaki bilgiler Eylül 2026 başlangıcına ait; eski raporlar `arsiv/eski-raporlar/` klasöründe.

# GlowGuide ürün listesi

7 Eylül 2026 · uygulamadaki "Admin: Katalogu Dışa Aktar" ile alındı.

## Excel'de açacakların

**`urunler.csv`** — 1.966 ürünün tamamı. Sütunlar:

| Sütun | Ne demek |
|---|---|
| marka | Ürünün markası |
| urun_adi | Uygulamadaki adı — eşleştirmede kullanılacak ad budur |
| kategori | Kayıtlıysa yazar, boşsa henüz atanmamış |
| fotograf_durumu | Aşağıdaki üç değerden biri |
| yeni_fotograf_adresi | Bulunduysa fotoğrafın adresi |
| urun_id | Firestore kimliği — geri yazarken bu şart |

`fotograf_durumu` değerleri:

- **BULUNDU (Korendy)** — 487 ürün, uygulandı ve canlıda görünüyor
- **zaten calisiyordu** — 23 ürün, fotoğrafı hep dışarıdaydı
- **EKSIK** — 1.456 ürün, aranacak olanlar

**`eksik-markalar.csv`** — 46 marka, hangisinde kaç ürün eksik. En çok
ürünü olan markadan başlamak en verimlisi.

## Ham dosyalar

- `1-katalog-tum-urunler.json` — dışa aktarmanın kendisi
- `2-korendy-eslesmeleri-uygulandi.json` — uygulanan 487 eşleşme, denetim
  için kaynak adı ve skoruyla birlikte
- `3-korendy-kaynak-listesi.json` — Korendy'nin 1.740 ürünü, fotoğraflarıyla
- `4-gratis-urun-adresleri.xml` — Gratis'in 13.975 ürün adresi

## Araştırırken bilmen gerekenler

**Kaynak ararken denenmiş olanlar:**

| Site | Durum |
|---|---|
| Korendy | Açık, Shopify listesi verdi — 487 ürün buradan geldi |
| Gratis | Site haritası açık, 13.975 ürün. Ama Clinique, Bioderma, La Roche-Posay, Vichy, Avène, CeraVe, The Ordinary **satmıyor** |
| Rossmann | Site haritası açık, marka kapsamı denenmedi |
| Sephora TR | Açık ama yalnızca 14 Clinique ürünü var |
| Watsons, Hepsiburada | Sunucu 403 veriyor |
| clinique.com | curl'e 403, **gerçek tarayıcıda açılıyor** |
| Open Beauty Facts | Açık ama ürün adları kısaltılmış, farklı ürünler tek kayda çöküyor — kullanılmadı |

**Fotoğraf adresi almanın yolu:** ürün sayfasındaki `og:image` etiketi.
Clinique'te denendi: sayfa 403 verse bile **görselin kendi adresi 200
veriyor**, yani uygulama yükleyebiliyor.

**Eşleştirmede uyulan kurallar** (yanlış ürüne yanlış fotoğraf gitmesin diye):

1. Marka iki tarafta da geçmeli
2. Kaynakta `kit / set / trial / mini` gibi ayırıcı kelime varsa bizde de olmalı
3. Ürün tipi tutmalı — krem ≠ tonik ≠ serum ≠ temizleyici ≠ güneş kremi
4. Yüzde ve konsantrasyon tutmalı (%8 AHA ile %5 AHA farklı ürün)
5. **Bir fotoğraf birden fazla ürüne atanamaz** — atanıyorsa o ürünler
   birbirinin kopyası olmalı, değilse eşleşme çökmüş demektir

5. kural olmadan şu hata çıkmıştı: Photoderm AR, Photoderm Cream,
Photoderm Golden, Photoderm Light ve Photoderm Spot — beşi de tek
fotoğrafa eşleşmişti.

## Katalogda fark edilen ayrı bir sorun

**49 kopya grubu, 56 fazladan kayıt.** Aynı ürün birden fazla kez kayıtlı:

```
Isntree Aloe Soothing Gel Fresh
Isntree Aloe Soothing Gel, Fresh
Isntree Aloe Soothing Gel Fresh Type
Isntree Aloe Soothing Gel
Isntree Aloe Soothing Gel (moisture)
```

Kullanıcı arama yapınca aynı ürünü üst üste görüyor. Bir kayıtta da yazım
hatası var: "Hy**u**laronic Acid Toner".
