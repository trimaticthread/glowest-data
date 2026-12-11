# -*- coding: utf-8 -*-
"""Kullaniciya giden her seyi masaustundeki tek klasorde toplar ve gunceller.

    python analiz/67_teslim_paketi.py
Once 64_sistem_karsilastir.py ve 66_rapor_excel.py calismis olmali (rapor + md bu klasore yazilir).

Masaustu/GlowGuide_Rapor/
    1_GlowGuide_Fotograf_Raporu.xlsx     tum durum raporu (66)
    2_Fotografi_Hazir_Urunler.md         fotografi hazir urun adlari (66)
    3_şeymaürünfotolar/                  teslim fotograflari, acik klasor (marka klasorleri) + raporun kopyasi
    3_şeymaürünfotolar.zip               ayni klasorun zip'i (Şeyma'ya gonderilecek)
    Kaynak/                              uygulamadan cekilen urun listesi (kullanicinin dosyalari)
    OKU-BENI.md
CSV koyulmaz: Turkce Excel virgullu CSV'yi tek sutuna yigiyor; her sey Excel raporunda.
"""
import os, io, sys, zipfile, shutil, datetime

K = r'C:/Users/Trimatic/Desktop/GlowGuide_Rapor'
os.makedirs(os.path.join(K, 'Kaynak'), exist_ok=True)
rapor = os.path.join(K, '1_GlowGuide_Fotograf_Raporu.xlsx')
assert os.path.exists(rapor), 'once analiz/66_rapor_excel.py'

kl = os.path.join(K, '3_şeymaürünfotolar')    # her seferinde bastan kurulur (yalniz bu betigin urettigi klasor)
if os.path.isdir(kl):
    shutil.rmtree(kl)
# ana set zaten temiz: kullanilmayacak urunlerin fotograflari 82_kapsam_ayir.py ile kapsam-disi-fotograflar/'a ayrildi
for d, _, fs in os.walk('guncel-fotograflar'):
    for f in fs:
        if f.lower().endswith('.jpg'):
            h = os.path.join(kl, os.path.relpath(d, 'guncel-fotograflar'))
            os.makedirs(h, exist_ok=True)
            shutil.copy2(os.path.join(d, f), os.path.join(h, f))
for d, _, fs in os.walk('yeni-urunler'):          # uygulamada olmayan yeni urunler
    for f in fs:
        if f.lower().endswith('.jpg'):
            h = os.path.join(kl, 'YENİ ÜRÜNLER', os.path.relpath(d, 'yeni-urunler'))
            os.makedirs(h, exist_ok=True)
            shutil.copy2(os.path.join(d, f), os.path.join(h, f))
shutil.copy2(rapor, os.path.join(kl, 'GlowGuide_Fotograf_Raporu.xlsx'))
av = os.path.join(K, '0_Ana_Veri.xlsx')                       # 91_ana_veri.py: tek tablo, ürün başına bir satır
if os.path.exists(av):
    shutil.copy2(av, os.path.join(kl, 'Ana_Veri.xlsx'))
yl = os.path.join(K, '5_Uygulama_Yukleme_Listesi.xlsx')      # 90_uygulama_yukleme.py: ürün kimliği -> fotoğraf eşleşmesi
if os.path.exists(yl):
    shutil.copy2(yl, os.path.join(kl, 'Uygulama_Yukleme_Listesi.xlsx'))
z = os.path.join(K, '3_şeymaürünfotolar.zip')
n = sum(f.lower().endswith('.jpg') for _, _, fs in os.walk(kl) for f in fs)
n_y = sum(f.lower().endswith('.jpg') for _, _, fs in os.walk('yeni-urunler') for f in fs)
if '--zip' in sys.argv:                         # zip yalniz gonderirken: python analiz/67_teslim_paketi.py --zip
    with zipfile.ZipFile(z + '.tmp', 'w', zipfile.ZIP_DEFLATED) as zf:
        for d, _, fs in os.walk(kl):
            for f in fs:
                p = os.path.join(d, f)
                zf.write(p, os.path.join('şeymaürünfotolar', os.path.relpath(p, kl)))
    os.replace(z + '.tmp', z)
elif os.path.exists(z):
    os.remove(z)                                # eski zip kalmasin: klasorle celismesin
io.open(os.path.join(K, 'OKU-BENI.md'), 'w', encoding='utf-8').write('''# GlowGuide fotoğraf çalışması — tek klasör

Güncelleme: %s

| Dosya | Ne |
|---|---|
| 0_Ana_Veri.xlsx | **Tek tablo**: her ürün bir satır (uygulamadakiler + bizim bulduklarımız), hazır mı, fotoğrafı, ne yapılacak. |
| 1_GlowGuide_Fotograf_Raporu.xlsx | **Buradan başlayın.** İlk sayfadaki "KISACA" kutusu durumu özetler; "Bekleyenler" sayfası sizden beklenen kararları gruplar halinde verir. |
| 2_Fotografi_Hazir_Urunler.md | Fotoğrafı hazır ürünlerin adları, markalara göre. |
| 3_şeymaürünfotolar/ | Teslim seti, açık klasör: %d fotoğraf = %d uygulama ürünü + %d yeni ürün ("YENİ ÜRÜNLER" alt klasörü), raporun kopyasıyla. Yalnız kullanılabilir ürünler; kural dışı ve Türkiye'de satılmayanların fotoğrafları projedeki kapsam-disi-fotograflar klasöründe (raporda "Kapsam dışı" / "Türkiye'de satılmıyor" durumunda). |
| 3_şeymaürünfotolar.zip | Yalnız gönderirken kurulur (python analiz/67_teslim_paketi.py --zip). |
| 5_Uygulama_Yukleme_Listesi.xlsx | Uygulamadaki eski fotoğrafların yerine konacak set: ürün kimliği -> zip içindeki fotoğraf; fotoğrafsız kalacak ürünler ve önerilen işlem. |
| 4_olmayan_urunler/ | Türkiye'de satılan ama formata uyan fotoğrafı bulunamayan yeni ürünler: en iyi kaynak görseller ve Şeyma'nın karar listesi. |
| Kaynak/ | Uygulamadan çekilen ürün listesi (karşılaştırmanın dayanağı). |
''' % (datetime.date.today().strftime('%d.%m.%Y'), n, n - n_y, n_y))
print('foto', n, '| uygulama', n - n_y, '| yeni', n_y, '| zip', ('%.1f MB' % (os.path.getsize(z) / 1e6)) if os.path.exists(z) else 'kurulmadı')
for f in sorted(os.listdir(K)):
    print(' ', f)
