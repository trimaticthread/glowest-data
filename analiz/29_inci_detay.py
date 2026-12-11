# -*- coding: utf-8 -*-
"""incidecoder'dan gelen INCI listesini detaylar.json'a isler.

5_detay.py Turkce kaynaklardan detay cikarir; oralarda bulunmayan urunler
icin incidecoder'in dogrulanmis icerik listesi kullanilir. Kart acildiginda
"icindekiler" ve ona bagli uygun/dikkat etiketleri bos kalmasin diye.

Zincirde 5_detay.py ile 6_uyari.py arasinda calisir.

    python analiz/29_inci_detay.py
"""
import json, os

KAYNAK = 'analiz/incidecoder.json'
DETAY = 'analiz/detaylar.json'


def main():
    if not os.path.exists(KAYNAK):
        print('%s yok - atlandi' % KAYNAK)
        return 0
    inc = json.load(open(KAYNAK, encoding='utf-8'))
    try:
        det = json.load(open(DETAY, encoding='utf-8'))
    except Exception:
        det = {}

    yeni, zengin = 0, 0
    for pid, v in inc.items():
        liste = [x for x in (v.get('inci') or []) if 1 < len(x) < 90]
        if not liste:
            continue
        d = det.get(pid)
        if d is None:
            det[pid] = {
                'tam_ad': v.get('ad', ''), 'marka': '', 'ad': v.get('ad', ''),
                'boyut': '', 'ozet': '', 'aciklama': '', 'ozellik': [],
                'kullanim': '', 'icindekiler': liste, 'uyarilar': [],
                'kaynak': 'incidecoder',
                'kaynak_url': 'https://incidecoder.com' + v.get('slug', ''),
            }
            yeni += 1
        elif not d.get('icindekiler'):
            d['icindekiler'] = liste
            d['inci_kaynak'] = 'incidecoder'
            d['inci_url'] = 'https://incidecoder.com' + v.get('slug', '')
            zengin += 1

    json.dump(det, open(DETAY, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    icerikli = sum(1 for v in det.values() if v.get('icindekiler'))
    print('yeni detay kaydi : %d' % yeni)
    print('INCI eklenen     : %d' % zengin)
    print('icerik listesi olan toplam: %d / %d' % (icerikli, len(det)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
