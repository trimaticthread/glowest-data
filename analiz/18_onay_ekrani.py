# -*- coding: utf-8 -*-
"""Onay bekleyenler icin ayri ekran verisi.

Panelin tamami 1.904 urun; onay bekleyen 218 tanesi orada kayboluyor.
Bu betik yalnizca onay bekleyenleri, BUYUK fotografla ve risk sirasina gore
ayri bir veri paketine koyar -> onay-ekrani.html

Sira: once dusuk guven (en riskli), sonra orta. Capraz dogrulanmis olanlar
sona atilir, cunku onlara bakmaya gerek yok.
"""
import sys, os, io, json, base64
sys.path.insert(0, 'analiz')
from PIL import Image

KLASOR = 'fotograflar'
BOY = 300


def kucult(pid):
    y = os.path.join(KLASOR, pid + '.webp')
    if not os.path.exists(y):
        return None
    try:
        im = Image.open(y).convert('RGB')
        im.thumbnail((BOY, BOY), Image.LANCZOS)
        t = io.BytesIO()
        im.save(t, 'WEBP', quality=78, method=4)
        return base64.b64encode(t.getvalue()).decode('ascii')
    except Exception:
        return None


def main():
    veri = json.load(open('analiz/veri.json', encoding='utf-8'))
    capraz = json.load(open('analiz/kaynak_capraz.json', encoding='utf-8'))
    try:
        det = json.load(open('analiz/detaylar.json', encoding='utf-8'))
    except Exception:
        det = {}

    sira = {'ZAYIF': 0, 'DUSUK': 1, 'ORTA': 2}
    bekleyen = []
    for u in veri['urunler']:
        if u['d'] != 'aday' or u.get('g') == 'YUKSEK':
            continue
        c = capraz.get(u['i'], {})
        d = det.get(u['i']) or {}
        bekleyen.append({
            'i': u['i'], 'm': u['m'], 'n': u['n'],
            'g': u.get('g', ''), 's': u.get('s', ''), 't': u.get('t', ''),
            'c': c.get('sonuc', ''), 'cf': c.get('fark'),
            'cm': (c.get('karsilastirilan') or [{}])[0].get('magaza', ''),
            'boyut': d.get('boyut', ''),
            'k64': kucult(u['i']),
        })
    # capraz dogrulanmis olanlar sona, riskli olanlar basa
    bekleyen.sort(key=lambda x: (x['c'] == 'DOGRULANDI',
                                 sira.get(x['g'], 3),
                                 x['m'], x['n']))

    dogrulanan = sum(1 for x in bekleyen if x['c'] == 'DOGRULANDI')
    paket = {
        'bekleyen': bekleyen,
        'toplam_aday': sum(1 for u in veri['urunler'] if u['d'] == 'aday'),
        'otomatik': sum(1 for u in veri['urunler']
                        if u['d'] == 'aday' and u.get('g') == 'YUKSEK'),
        'capraz_dogrulanan': dogrulanan,
        'gercek_kalan': len(bekleyen) - dogrulanan,
    }
    json.dump(paket, open('analiz/onay_verisi.json', 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    print('onay bekleyen      : %d' % len(bekleyen))
    print('  capraz dogrulanan: %d  (sona atildi)' % dogrulanan)
    print('  gercek kalan     : %d' % paket['gercek_kalan'])
    print('otomatik onayli    : %d' % paket['otomatik'])
    print('veri boyutu        : %.1f MB'
          % (os.path.getsize('analiz/onay_verisi.json') / 1048576))


if __name__ == '__main__':
    main()
