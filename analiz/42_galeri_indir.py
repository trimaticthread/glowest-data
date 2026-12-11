# -*- coding: utf-8 -*-
"""Magaza galerilerini toplu indirir (tarayici disindan acilan magazalar icin).

    python analiz/42_galeri_indir.py gratis  <liste.txt>  <hedef_klasor>
        liste satiri: <gratis_id> <ad1>,<ad2>,...   (getImage adlari)
    python analiz/42_galeri_indir.py rossmann <bulunan.csv> <hedef_klasor>
        41_magaza_bul.py ciktisindaki Rossmann satirlarinin tum fotograflari
"""
import sys, os, io, csv, urllib.request, concurrent.futures as cf

UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/130.0 Safari/537.36')}


def indir(t):
    adres, yol = t
    if os.path.exists(yol) and os.path.getsize(yol):
        return 'var'
    hata = ''
    for _ in range(3):
        try:
            d = urllib.request.urlopen(urllib.request.Request(adres, headers=UA), timeout=30).read()
            open(yol, 'wb').write(d)
            return 'ok'
        except Exception as e:
            hata = str(e)
    return 'HATA ' + hata


def main():
    tur, girdi, hedef = sys.argv[1:4]
    isler = []
    if tur == 'gratis':
        for satir in io.open(girdi, encoding='utf-8'):
            p = satir.split()
            if len(p) < 2:
                continue
            os.makedirs(os.path.join(hedef, p[0]), exist_ok=True)
            for ad in p[1].split(','):
                isler.append(('https://api.gratis.retter.io/1oakekr4e/CALL/Image/getImage/%s_1024x1024.jpg' % ad,
                              os.path.join(hedef, p[0], ad[-2:] + '_' + ad + '.img')))
    else:
        for s in csv.DictReader(io.open(girdi, encoding='utf-8-sig')):
            if s['magaza'] != 'Rossmann':
                continue
            kod = s['adres'].rstrip('/').split('-p-')[-1]
            os.makedirs(os.path.join(hedef, kod), exist_ok=True)
            for i, u in enumerate(s['fotograflar'].split()):
                isler.append((u, os.path.join(hedef, kod, '%02d_%s' % (i, os.path.basename(u)[:12]))))
    with cf.ThreadPoolExecutor(6) as ex:
        sonuc = list(ex.map(indir, isler))
    print('toplam', len(isler), 'ok', sonuc.count('ok'), 'var', sonuc.count('var'),
          'hata', [s for s in sonuc if s.startswith('HATA')][:3])


if __name__ == '__main__':
    main()
