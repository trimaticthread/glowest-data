# -*- coding: utf-8 -*-
"""Elle dogrulanmis katalog <-> magaza eslesmeleri.

Bazi markalarda katalog adi ile magaza adi ayni dili bile konusmuyor
(Wiwify: katalog Ingilizce, magaza Turkce). Otomatik eslestirici bunlari
guvenle bulamaz; asagidaki eslesmeler iki liste yan yana konarak tek tek
dogrulandi. Magaza adi ONEK olarak yazilir, tam eslesme aranir.

    python analiz/32_elle_eslesme.py [--yaz]
"""
import sys, os, io, json, glob, unicodedata, re

sys.path.insert(0, 'analiz')

BULGU = 'analiz/elle_bulgu.txt'

# (katalog urun id onegi, magaza dosyasi, magaza adi onegi)
ESLESME = [
    # --- Wiwify: magazada adin Turkcesi duruyor ---
    ('4O99mZAO', 'wiwify', 'Aloe Vera ve Papatya Özlü, Arındırıcı Yüz Temizleme'),
    ('fU3JKcRW', 'wiwify', 'Aloe Vera Özlü, Leke Karşıtı, Cilt Tonu Eşitleyici'),
    ('VTddevmH', 'wiwify', 'Sivilce ve Siyah Nokta Karşıtı, Aydınlatıcı Ni'),
    ('9A4pUnTj', 'wiwify', 'Akne Karşıtı ve Gözenek Sıkılaştırıcı, Aha'),
    ('O360Xmug', 'wiwify', 'Leke Karşıtı ve Cilt Tonu Eşitleyici Arbutin'),
    ('rDnsVfLq', 'wiwify', 'Torbalanma ve Morluk Karşıtı, Aydınlatıcı Göz'),
    ('nkqDMkHs', 'wiwify', 'Aydınlatıcı ve Cilt Tonu Eşitleyici C Vitamini'),
    ('xnZzJP4e', 'wiwify', 'Renewal AHA %12 Derinlemesine Arındırıcı'),
    ('4JjWioDk', 'wiwify', 'Cilt Yenileyici ve Gözenek Sıkılaştırıcı, Siya'),
    ('IWlK0lI5', 'wiwify', 'Yatıştırıcı, Onarıcı, Yüksek Korumalı, Centell'),
    ('canRISHo', 'wiwify', 'SPF 15 UV Korumalı, Şeffaf & Parlak Bitişli'),
    ('JlqYEwM1', 'wiwify', 'Su Bazlı, 24 Saat Etkili, Yoğun Nemlendirici'),
    ('zDLlPuX3', 'wiwify', 'Su Bazlı, Bariyer Onarıcı, Non Komedojenik'),
    ('sIOG3gSM', 'wiwify', 'Yoğun Nemlendirici ve Onarıcı Vücut Kremi %5 U'),
    ('SWxd4KPp', 'wiwify', 'Yoğun Nemlendirici ve Onarıcı Vücut Kremi %5 U'),

    # --- Cream Co.: katalogda tarif, magazada kisa ad. Eslesmeler magazanin
    #     Turkce urun aciklamasi okunarak dogrulandi.
    ('kfuNFo7N', 'creamco', 'Tea Tree Balance Jelly Cleanser - 100'),
    ('XY2lEEef', 'creamco', 'BHA/PHA Niacinamide Toner'),
    ('SYhj5H9Z', 'creamco', 'Heartleaf Balance Face Mist'),
    ('yPpemMNr', 'creamco', 'SOS Serum'),
    ('qg4PCZXz', 'creamco', 'Moisturizer'),
    ('ezkQZWKe', 'creamco', 'Cloud Milk Serum'),
    ('tjbSZOFB', 'creamco', 'Cloud Moisturizer'),
    ('gyJYSPrb', 'creamco', 'Peptide Glow Eye Cream'),

    # --- Yves Rocher: katalog adi Fransizca, kaynak sitesi urun adresinden
    #     turetilmis metin. Disil/eril ekler (regenerante/regenerant) otomatik
    #     eslestirmeyi kesiyor; asagidakiler tek tek dogrulandi.
    ('2XhYNJ4p', 'yvesrocherfr', 'creme de jour bouclier uv multi protection spf 50'),
    ('67hw9PyV', 'yvesrocherfr', 'creme de nuit creme anti rides bienfaisante nuit'),
    ('qopguxIQ', 'yvesrocherfr', 'creme de jour grand soin regenerant'),
    ('rIW9ywC5', 'yvesrocherfr', 'contour des yeux soin regard anti cernes'),
    ('ey4zZMVo', 'yvesrocherfr', 'serum concentre repulpant anti age cellulaire'),
    ('BkouuNJB', 'yvesrocherfr', 'creme de jour creme anti rides bienfaisante jour'),
    # AFQku9m9 (Leke Karsiti Aydinlatici Tonik) ve 8pXKgOtE (Puruzsuzlestirici
    # Yenileyici Serum) magazada karsiligi net degil - bilerek bos birakildi.
]


def sade(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', s).strip().lower()


def magaza(dosya):
    """Shopify dokumu (.jsonl) ya da fotografli site haritasi (.xml)."""
    from ortak import load_korendy, load_gratis
    out = []
    if os.path.exists('kaynak/%s.jsonl' % dosya):
        for p in load_korendy('kaynak/%s.jsonl' % dosya):
            if p.get('images'):
                out.append((p.get('title', ''), p['images'][0]['src'].split('?')[0]))
    elif os.path.exists('kaynak/%s.xml' % dosya):
        for r in load_gratis('kaynak/%s.xml' % dosya):
            if r.get('image'):
                out.append((r['title'], r['image']))
    return out


def tam_id(onek):
    for x in json.load(open('analiz/sorgular.json', encoding='utf-8')):
        if x[0].startswith(onek):
            return x[0]
    return None


def main():
    yaz = '--yaz' in sys.argv
    onbellek, satirlar, eksik = {}, [], []
    for pid, dosya, onek in ESLESME:
        if dosya not in onbellek:
            onbellek[dosya] = magaza(dosya)
        hedef = sade(onek)
        bulunan = [(t, f) for t, f in onbellek[dosya] if sade(t).startswith(hedef)]
        tam = tam_id(pid)
        if not bulunan or not tam:
            eksik.append((pid, onek, len(bulunan)))
            continue
        satirlar.append('%s %s' % (tam, bulunan[0][1]))
        print('  %s -> %s' % (pid, bulunan[0][0][:58]))

    if eksik:
        print('\nESLESMEYEN (%d):' % len(eksik))
        for pid, onek, n in eksik:
            print('  %s  %-46s  aday %d' % (pid, onek[:46], n))

    if yaz and satirlar:
        with io.open(BULGU, 'a', encoding='utf-8') as f:
            f.write('\n'.join(satirlar) + '\n')
        print('\n-> %s dosyasina %d satir eklendi' % (BULGU, len(satirlar)))
    else:
        print('\n(yazmak icin --yaz)  hazir satir: %d' % len(satirlar))
    return 0


if __name__ == '__main__':
    sys.exit(main())
