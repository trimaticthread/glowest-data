# -*- coding: utf-8 -*-
"""Elle magaza dogrulamasi -> analiz/guncel/ai_mod/dogrulama.json (69_ai_kararlar.py okur). Anahtar: urun kimliginin ilk 6 harfi."""
import io, csv, json
U = [r['urun_id'] for r in csv.DictReader(io.open('urunler.csv', encoding='utf-8-sig'))]
ID = lambda s: [i for i in U if i.startswith(s)][0]
TY = 'Trendyol'
KUTU = 'Satışta (%s) ama bulunan fotoğraflarda ürün kutusunun önünde / kutuyla birlikte'
SUS = 'Satışta (%s) ama bulunan fotoğrafların hepsi süslü (renkli zemin, sahne, birden çok ürün)'
D = {
 'eEi5fu': ('uretimden_kalkti', "Üretimden kalktı: The Ordinary resmi sitesinde artık yok; Türkiye mağazalarında da bulunamadı (Google AI Modu 'satışta' dedi ama doğrulanamadı)", 'Uygulamada tutulsun mu?'),
 'RQKCD1': ('uretimden_kalkti', "Üretimden kalktı: The Ordinary resmi sitesinde artık yok; Türkiye mağazalarında da bulunamadı (Google AI Modu 'satışta' dedi ama doğrulanamadı)", 'Uygulamada tutulsun mu?'),
 'HYIN9s': ('karar', "Böyle bir The Ordinary ürünü hiç olmamış (resmi ürün listesinde yok, Google AI Modu da doğruluyor); kayıt hatalı olabilir", 'Uygulamadan silinsin mi?'),
 'DaaPlQ': ('kutulu', KUTU % 'Isntree resmi sitesi, Trendyol', 'Kutusuz temiz fotoğraf'),
 'ccm9XS': ('adi_degisti', "Adı değişti: Spot Saver serisi 'Mugwort Calming' adını aldı (Google AI Modu + Isntree'nin diğer ürünleri); yeni adıyla da Türkiye'de ve resmi sitede temiz fotoğraf bulunamadı", 'Yeni adıyla fotoğraf', 'Isntree Spot Saver Mugwort Gauze Mask', 'Isntree Mugwort Calming Gauze Mask'),
 '9fQNM9': ('adi_degisti', "Adı değişti: Spot Saver serisi 'Mugwort Calming' adını aldı (Google AI Modu + Isntree'nin diğer ürünleri); yeni adıyla da Türkiye'de ve resmi sitede temiz fotoğraf bulunamadı", 'Yeni adıyla fotoğraf', 'Isntree Spot Saver Mugwort Toner Pads', 'Isntree Mugwort Calming Toner Pads'),
 'd2YAtS': ('suslu', SUS % 'Trendyol JUMISO mağazası', 'Süssüz, beyaz zeminli fotoğraf'),
 'I4lEwN': ('suslu', SUS % 'Trendyol JUMISO mağazası', 'Süssüz, beyaz zeminli fotoğraf'),
 'zoDEAy': ('diger', 'Satışta (JUMISO ABD resmi sitesi) ama tek temiz fotoğrafta ped şişenin önünü kapatıyor; Türkiye mağazalarında bulunamadı', 'Ürünü tek başına gösteren fotoğraf'),
 'X1cF8b': ('adi_degisti', "Adı değişti: yeni adı 'Urea 5% Face Cream' (JUMISO ABD resmi sitesi); orada yalnız tanıtım görselleri var, Türkiye'de satılmıyor", 'Yeni adıyla temiz fotoğraf', 'JUMISO Urea 5 Intensive Moisture Cream', 'JUMISO Urea 5% Face Cream'),
 'tCk8GU': ('adi_degisti', "Adı değişti: Avène Cold Cream vücut losyonu Avrupa'da 'Lotion Corporelle' (Vücut Sütü) adıyla satılıyor (Google AI Modu); Türkiye mağazalarında temiz fotoğrafı bulunamadı", 'Yeni adıyla fotoğraf', 'Avène Cold Cream Moisturizing Body Lotion', 'Avène Cold Cream Lotion Corporelle (Vücut Sütü)'),
 'fUwOZs': ('zemin', "Satışta (Janssen Cosmetics resmi sitesi, Almanya) ama Türkiye mağazalarında bulunamadı; resmi fotoğraflar gri zeminli", 'Beyaz zeminli fotoğraf'),
 'JXpm45': ('zemin', "Satışta (Janssen Cosmetics resmi sitesi, Almanya) ama Türkiye mağazalarında bulunamadı; resmi fotoğraflar gri zeminli", 'Beyaz zeminli fotoğraf'),
 'VQqql1': ('zemin', "Satışta (Janssen Cosmetics resmi sitesi, Almanya) ama Türkiye mağazalarında bulunamadı; resmi fotoğraflar gri zeminli", 'Beyaz zeminli fotoğraf'),
 'za4OUZ': ('adi_degisti', "Adı değişti: yeni adı 'Purifying Cleansing Gel'; Trendyol'da satışta ama fotoğraflarda ürün kutusunun önünde", 'Yeni adıyla kutusuz fotoğraf', 'Janssen Cosmetics Clarifying Cleansing Gel', 'Janssen Cosmetics Purifying Cleansing Gel'),
 '8Cd4md': ('adi_degisti', "Adı değişti: yeni adı 'Intense Clearing Mask'; Trendyol'da satışta ama fotoğraflarda ürün kutusunun önünde", 'Yeni adıyla kutusuz fotoğraf', 'Janssen Cosmetics Purifying Mask', 'Janssen Cosmetics Intense Clearing Mask'),
 'ibXXeU': ('adi_degisti', "Adı değişti: Google AI Modu'na göre yeni adı 'Lifting & Recovery Cream'; yeni adıyla Türkiye mağazalarında bulunamadı", 'Yeni adıyla fotoğraf', 'Janssen Cosmetics Crema Lifting', 'Janssen Cosmetics Lifting & Recovery Cream'),
 'GIZfIk': ('kutulu', KUTU % TY, 'Kutusuz temiz fotoğraf'),
 '5Y4iVr': ('kutulu', KUTU % TY, 'Kutusuz temiz fotoğraf'),
 'CCSYUV': ('kutulu', KUTU % TY, 'Kutusuz temiz fotoğraf'),
 'bdW4F0': ('suslu', "Korendy'de listeli (şu an stokta yok) ama fotoğrafların hepsi süslü (sahne, birden çok ürün)", 'Süssüz, beyaz zeminli fotoğraf'),
 'duHe68': ('adi_degisti', "Adı değişti: Fransa'da 'Photoderm Bronz Huile Sèche' adıyla satılıyor (Google AI Modu); Türkiye mağazalarında bulunamadı", 'Yeni adıyla fotoğraf', 'Bioderma Photoderm Bronz Dry Oil SPF30', 'Bioderma Photoderm Bronz Huile Sèche SPF30'),
 'oACqF9': ('kopya', "Aynı ürün uygulamada iki kez var: 'By Wishtrend Blue Oasis Aloe Hydrating Serum' kaydının fotoğrafı hazır (Trendyol'da satışta)", 'Asıl kayıtla birleştirilebilir'),
 'dBDOnw': ('yurt_disi', "Türkiye'de Sevil'de listeli ama stokta yok ve ilanda ürün fotoğrafı yok; La Mer resmi siteleri otomatik erişime kapalı", 'Yurt dışı resmi siteden'),
}
CC = "Adı değişti: Cream Co. bütün serisini İngilizce adlarla yeniledi; markanın sitesinde (creamco.com.tr) bugünkü adı '%s'. Bulunan bütün fotoğraflar süslü (krem lekesi, damla, yazı) — Gratis, Trendyol ve markanın sitesi kontrol edildi"
for k, yeni, eski in [('qg4PCZ', 'Moisturizer', 'Cilt Tonu Eşitleyici Aydınlatıcı Su Bazlı Nemlendirici'),
                      ('tjbSZO', 'Cloud Moisturizer', 'Hassas Ciltler İçin Yatıştırıcı Onarıcı Su Bazlı Nemlendirici'),
                      ('ezkQZW', 'Cloud Milk Serum', 'Hassas Ciltler İçin Yatıştırıcı Onarıcı Bariyer Serum'),
                      ('IMslmH', 'Hyaluronic Acid & Peptide Serum', 'Nemlendirici Dolgunlaştırıcı Canlandırıcı Serum (Peptit + HA)'),
                      ('gyJYSP', 'Peptide Glow Eye Cream', 'Koyu Halka Karşıtı Nemlendirici Canlandırıcı Göz Kremi'),
                      ('ktlYhE', 'Hyaluronic Acid Glow Jelly Cleanser', 'Canlandırıcı Nemlendirici Aydınlatıcı Jel Temizleyici'),
                      ('4eQxRw', 'Balm Cleanser', 'Nemlendirici Canlandırıcı Aydınlatıcı Balm Temizleyici'),
                      ('n5S3nQ', 'Cream Cleanser', 'Tek Adımda Çift Aşamalı Temizlik Sağlayan Krem Temizleyici'),
                      ('WYFtuH', 'SOS Serum', 'Akne & Leke Karşıtı Bariyer Onarıcı Yenileyici Serum (SOS Serum)')]:
    D[k] = ('adi_degisti', CC % yeni, 'Yeni adıyla süssüz fotoğraf', 'Cream Co. ' + eski, 'Cream Co. ' + yeni)
out = {}
for k, v in D.items():
    d = {'kategori': v[0], 'neden': v[1], 'gereken': v[2]}
    if len(v) > 3:
        d['eski_ad'], d['yeni_ad'] = v[3], v[4]
    out[ID(k)] = d
json.dump(out, open('analiz/guncel/ai_mod/dogrulama.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out))
