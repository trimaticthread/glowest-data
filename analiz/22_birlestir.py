# -*- coding: utf-8 -*-
"""Google aramasindan gelen adaylari ana aday listesine katar.

2_foto.py kendi kaynaklarindan bulur; bu betik onun bulamadiklarini
Google uzerinden bulunanlarla tamamlar. Cakisma olmaz: yalnizca ana listede
HIC OLMAYAN urunler eklenir ve kullanilmis bir fotograf ikinci kez atanmaz.

    python analiz/22_birlestir.py
"""
import json, io, os

ANA = 'analiz/yeni_fotograflar.json'
EKLER = ['analiz/google_adaylari.json', 'analiz/slug_adaylari.json']


def main():
    ana = json.load(open(ANA, encoding='utf-8'))
    ek = []
    for y in EKLER:
        try:
            ek += json.load(open(y, encoding='utf-8'))
        except Exception:
            pass
    if not ek:
        print('ek aday dosyasi yok'); return

    var = {x['id'] for x in ana}
    # Kac urunde kullanildi? Ayni fotografin iki kayda dusmesi mesru olabilir
    # (katalogda ayni urun iki kez, ya da magaza tek fotograf yayinlamis).
    # Ucuncuye izin vermiyoruz: orada artik yanlis yayilma baslar.
    from collections import Counter
    sayac = Counter(x['foto'] for x in ana)
    AZAMI = 2
    try:
        red = json.load(open('analiz/red_listesi.json', encoding='utf-8'))
        red = {k: set(v if isinstance(v, list) else [v]) for k, v in red.items()}
    except Exception:
        red = {}

    eklendi = 0
    for x in ek:
        if x['id'] in var or sayac[x['foto']] >= AZAMI:
            continue
        if x['foto'] in red.get(x['id'], ()):
            continue
        ana.append(x)
        var.add(x['id'])
        sayac[x['foto']] += 1
        eklendi += 1

    ana.sort(key=lambda x: (x['marka'], x['ad']))
    json.dump(ana, open(ANA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    import csv
    with io.open('analiz/yeni_fotograflar.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['urun_id', 'marka', 'urun_adi', 'guven', 'puan', 'kaynak',
                    'kaynak_urun_adi', 'fotograf_adresi', 'kaynak_sayfa'])
        for x in ana:
            w.writerow([x['id'], x['marka'], x['ad'], x['guven'], x['puan'], x['kaynak'],
                        x['kaynak_tam_ad'], x['foto'], x['urun_url']])

    print('ek aday (Google+slug): %d' % len(ek))
    print('ana listeye eklenen : %d' % eklendi)
    print('toplam aday         : %d' % len(ana))
    print('guven dagilimi      :', dict(Counter(x['guven'] for x in ana)))


if __name__ == '__main__':
    main()
