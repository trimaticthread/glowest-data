# -*- coding: utf-8 -*-
"""Kaynaklar arasi capraz dogrulama - arama motoruna gerek yok.

Fikir: elimizde 17 ayri magaza katalogu var. Bir urunun fotografini
dermoeczanem'den aldiysak, ayni urunu sevil'de, narecza'da, cosmetica'da da
bulup gorsellerini karsilastirabiliriz. Iki bagimsiz magaza ayni gorseli
gosteriyorsa fotograf o urune aittir.

Bu, arama motorundan daha guvenilir: sonuclar reklam/alakasiz sayfa icermiyor,
hepsi urun sayfasi ve hepsi Turkiye pazarindan.

    python analiz/16_kaynaklar_arasi.py           hepsi
    python analiz/16_kaynaklar_arasi.py 60        ilk 60 (deneme)

Sonuc (analiz/kaynak_capraz.json)
  DOGRULANDI  baska magazada ayni gorsel  (algisal fark <= 6)
  BENZER      yakin gorsel                (7-14)
  CELISKI     baska magazada bambaska gorsel  -> supheli
  TEK KAYNAK  urun baska magazada bulunamadi
"""
import sys, os, io, json, time, urllib.request
import concurrent.futures as cf
from collections import Counter, defaultdict
from PIL import Image

sys.path.insert(0, 'analiz')
from ortak import load_catalog, types_of, pcts, spf, fold
import importlib.util

_sp = importlib.util.spec_from_file_location('foto', 'analiz/2_foto.py')
foto = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(foto)

KLASOR = 'fotograflar'
CIKTI = 'analiz/kaynak_capraz.json'
UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'),
      'Accept': 'image/avif,image/webp,image/*,*/*;q=0.8'}


def indir(u, n=3000000):
    try:
        r = urllib.request.Request(u, headers=UA)
        with urllib.request.urlopen(r, timeout=25) as f:
            return f.read(n)
    except Exception:
        return None


def gri(im, en, boy):
    return im.convert('L').resize((en, boy), Image.LANCZOS)


def dhash(im, k=8):
    p = list(gri(im, k + 1, k).getdata())
    b = 0
    for y in range(k):
        for x in range(k):
            i = y * (k + 1) + x
            b = (b << 1) | (1 if p[i] > p[i + 1] else 0)
    return b


def ahash(im, k=8):
    p = list(gri(im, k, k).getdata())
    o = sum(p) / len(p)
    b = 0
    for v in p:
        b = (b << 1) | (1 if v > o else 0)
    return b


def mesafe(a, b):
    return bin(a ^ b).count('1')


def iz_bayt(ham):
    try:
        im = Image.open(io.BytesIO(ham))
        im.load()
        return dhash(im), ahash(im)
    except Exception:
        return None


def iz_dosya(pid):
    y = os.path.join(KLASOR, pid + '.webp')
    if not os.path.exists(y):
        return None
    try:
        im = Image.open(y)
        im.load()
        return dhash(im), ahash(im)
    except Exception:
        return None


def main():
    cat = load_catalog()
    by_id = {p['id']: p for p in cat}
    adaylar = json.load(open('analiz/yeni_fotograflar.json', encoding='utf-8'))
    sinir = next((int(a) for a in sys.argv[1:] if a.isdigit()), None)
    if sinir:
        adaylar = adaylar[:sinir]

    foto.ayirt_edici_kavram_kur(cat)
    kaynaklar = foto.hazirla(foto.korendy_kaynagi() + foto.gratis_kaynagi() + foto.ek_kaynaklar())
    foto.idf_kur(kaynaklar)
    kaynak_sayisi = len({s['kaynak'] for s in kaynaklar})
    print('%d kayit, %d ayri magaza\n' % (len(kaynaklar), kaynak_sayisi))

    def alternatifler(x):
        """Ayni urunu BASKA magazalarda bul."""
        p = by_id.get(x['id'])
        if not p:
            return []
        p = dict(p)
        p['_mv'] = foto.marka_varyantlari(p['brand'])
        p['_tip'] = types_of(p['name'])
        p['_var'] = foto.varyantlar(p['name'])
        p['_pct'] = pcts(p['name'])
        p['_spf'] = spf(fold(p['name']))
        p['_ay'] = foto.ayirt_edici(p['name'], p['brand'])
        p['brand'] = by_id[x['id']]['brand']
        en_iyi = {}
        for s in kaynaklar:
            if s['kaynak'] == x['kaynak'] or s['foto'] == x['foto']:
                continue
            if not any(mv in s['_fold'] for mv in p['_mv']):
                continue
            if foto.gecerli(p, s):
                continue
            sk = foto.puan(p, s)
            if sk < 0.62:                       # yalnizca guclu alternatifler
                continue
            o = en_iyi.get(s['kaynak'])
            if not o or sk > o[0]:
                en_iyi[s['kaynak']] = (sk, s)
        return [v[1] for v in sorted(en_iyi.values(), key=lambda t: -t[0])][:3]

    def kontrol(x):
        biz = iz_dosya(x['id'])
        if not biz:
            return x['id'], {'sonuc': 'FOTOGRAF YOK'}
        alt = alternatifler(x)
        if not alt:
            return x['id'], {'sonuc': 'TEK KAYNAK', 'kaynak': x['kaynak']}
        bulgular, en_yakin = [], 99
        for s in alt:
            ham = indir(s['foto'])
            if not ham:
                continue
            iz = iz_bayt(ham)
            if not iz:
                continue
            d = min(mesafe(biz[0], iz[0]), mesafe(biz[1], iz[1]))
            bulgular.append({'magaza': s['kaynak'], 'ad': s['tam_ad'][:70],
                             'gorsel': s['foto'], 'fark': d})
            en_yakin = min(en_yakin, d)
            time.sleep(0.05)
        if not bulgular:
            return x['id'], {'sonuc': 'TEK KAYNAK', 'kaynak': x['kaynak']}
        sonuc = ('DOGRULANDI' if en_yakin <= 6 else
                 'BENZER' if en_yakin <= 14 else 'CELISKI')
        return x['id'], {'sonuc': sonuc, 'fark': en_yakin, 'kaynak': x['kaynak'],
                         'karsilastirilan': sorted(bulgular, key=lambda b: b['fark'])[:3]}

    try:
        out = json.load(open(CIKTI, encoding='utf-8'))
    except Exception:
        out = {}
    say = Counter()
    n = 0
    with cf.ThreadPoolExecutor(10) as ex:
        for pid, r in ex.map(kontrol, adaylar):
            out[pid] = r
            say[r['sonuc']] += 1
            n += 1
            if n % 50 == 0 or n == len(adaylar):
                print('  %d/%d  %s' % (n, len(adaylar), dict(say)))
                json.dump(out, open(CIKTI, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    json.dump(out, open(CIKTI, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('\nSONUC')
    for k in ['DOGRULANDI', 'BENZER', 'CELISKI', 'TEK KAYNAK', 'FOTOGRAF YOK']:
        if say[k]:
            print('  %-12s %4d' % (k, say[k]))
    print('\n-> %s' % CIKTI)


if __name__ == '__main__':
    main()
