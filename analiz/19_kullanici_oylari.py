# -*- coding: utf-8 -*-
"""Kullanicinin panellerde verdigi kararlari boru hattina isler.

Kararlar artifact veritabanindan geliyor (analiz/kullanici/ altina indirilir).
  ok  -> onaylandi, fotograf kesinlesir
  no  -> reddedildi, o adres bu urun icin bir daha kullanilmaz ve yeni aday aranir

Cikti
  analiz/kullanici_onaylari.json   onaylanan urun kimlikleri
  analiz/red_listesi.json          kullanicinin redleri de eklenmis hali
"""
import sys, json, io, os, glob

KLASOR = 'analiz/kullanici'


def oylari_topla():
    """Indirilen db belgelerinden {urun_id: 'ok'|'no'} birlestir."""
    oylar = {}
    for yol in glob.glob(os.path.join(KLASOR, '**', '*.json'), recursive=True):
        try:
            d = json.load(open(yol, encoding='utf-8'))
        except Exception:
            continue
        govde = d.get('data', d)
        o = govde.get('oylar')
        if isinstance(o, dict):
            for k, v in o.items():
                if v in ('ok', 'no'):
                    oylar[k] = v          # sonraki dosya oncekini ezer
            print('  %-42s %d karar' % (os.path.basename(yol), len(o)))
    return oylar


def main():
    oylar = oylari_topla()
    if not oylar:
        print('karar bulunamadi - once db indirilmeli'); return 1

    onay = [k for k, v in oylar.items() if v == 'ok']
    red = [k for k, v in oylar.items() if v == 'no']
    print('\ntoplam karar : %d' % len(oylar))
    print('  onaylanan  : %d' % len(onay))
    print('  reddedilen : %d' % len(red))

    adaylar = {x['id']: x for x in
               json.load(open('analiz/yeni_fotograflar.json', encoding='utf-8'))}

    # onaylananlari kaydet
    json.dump(sorted(onay), open('analiz/kullanici_onaylari.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)

    # redleri urun bazli red listesine ekle
    try:
        rl = json.load(open('analiz/red_listesi.json', encoding='utf-8'))
    except Exception:
        rl = {}
    for k, v in list(rl.items()):
        if isinstance(v, str):
            rl[k] = [v]

    yeni, bulunamadi = 0, 0
    detay = []
    for pid in red:
        x = adaylar.get(pid)
        if not x:
            bulunamadi += 1
            continue
        liste = rl.setdefault(pid, [])
        if x['foto'] in liste:
            continue
        liste.append(x['foto'])
        yeni += 1
        detay.append((x['marka'], x['ad'], x['kaynak'], x['kaynak_tam_ad'][:70], x['foto']))

    json.dump(rl, open('analiz/red_listesi.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)

    print('\nred listesine eklenen : %d adres' % yeni)
    if bulunamadi:
        print('  (%d karar guncel aday listesinde yok, atlandi)' % bulunamadi)

    with io.open('analiz/kullanici_redleri.csv', 'w', encoding='utf-8-sig', newline='') as f:
        import csv
        w = csv.writer(f)
        w.writerow(['marka', 'urun_adi', 'kaynak', 'reddedilen_kaynak_adi', 'adres'])
        w.writerows(detay)

    # onaylananlardan ornek
    if onay:
        print('\nonayladiklarindan ornek:')
        for pid in onay[:6]:
            x = adaylar.get(pid)
            if x:
                print('   %-28s %s' % (x['marka'][:28], x['ad'][:52]))
    print('\n-> analiz/kullanici_onaylari.json')
    print('-> analiz/kullanici_redleri.csv')
    print('-> analiz/red_listesi.json guncellendi')
    return 0


if __name__ == '__main__':
    sys.exit(main())
