# -*- coding: utf-8 -*-
"""Aday fotograf adreslerini gercekten aciliyor mu diye dener.

Eslesen ama 404 veren adres, hic eslesmemekten kotudur - kartta kirik gorsel
cikar. Bulunan olu adresler analiz/olu_adresler.json'a yazilir; 2_foto.py
sonraki calismasinda o adresleri kaynak havuzundan atar ve urune ikinci en iyi
adayi verir.

    python analiz/8_dogrula.py           adaylari dene
    python analiz/8_dogrula.py --hepsi   calisan 510 adresi de dene
"""
import sys, json, io, csv, urllib.request, concurrent.futures as cf
from collections import defaultdict
sys.path.insert(0, 'analiz')
from ortak import load_csv

UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/126.0 Safari/537.36'),
      'Accept': 'image/avif,image/webp,image/*,*/*;q=0.8'}


def kesin_mi(hata):
    """Adres gercekten mi olu, yoksa baglanti mi koptu? Yalniz sunucunun
    verdigi cevaplar (HTTP kodu, gorsel olmayan icerik) kesin sayilir; SSL /
    zaman asimi gibi baglanti hatalari gecicidir ve olu listesine yazilmaz."""
    return hata.startswith(('HTTP ', 'gorsel degil', 'cok kucuk', 'bos yanit'))


def dene(u):
    # Baglanti hatasinda (SSL koptu, zaman asimi) iki kez daha dene; ayni
    # anda cok istek atinca CDN baglantiyi kesebiliyor.
    import time
    for i in range(3):
        u, hata = _dene(u)
        if not hata or kesin_mi(hata):
            return u, hata
        time.sleep(1.5 * (i + 1))
    return u, hata


def _dene(u):
    try:
        r = urllib.request.Request(u, headers=UA)
        with urllib.request.urlopen(r, timeout=25) as f:
            bas = f.read(1024)
            tur = f.headers.get('Content-Type', '')
            boy = f.headers.get('Content-Length')
            if f.status != 200:
                return u, 'HTTP %s' % f.status
            if 'image' not in tur.lower():
                return u, 'gorsel degil (%s)' % tur.split(';')[0]
            if boy and int(boy) < 900:
                return u, 'cok kucuk (%s bayt)' % boy
            if not bas:
                return u, 'bos yanit'
            return u, ''
    except Exception as e:
        return u, 'HTTP %s' % getattr(e, 'code', None) if getattr(e, 'code', None) else str(e)[:50]


def main():
    hepsi = '--hepsi' in sys.argv
    adaylar = json.load(open('analiz/yeni_fotograflar.json', encoding='utf-8'))
    islem = [(x['foto'], x['kaynak']) for x in adaylar]
    if hepsi:
        for r in load_csv():
            a = (r.get('yeni_fotograf_adresi') or '').strip()
            if a:
                islem.append((a, 'mevcut'))
    try:
        eski = json.load(open('analiz/olu_adresler.json', encoding='utf-8'))
    except Exception:
        eski = {}
    if '--yeniden' in sys.argv:
        # Gecmiste baglanti hatasiyla olu yazilmis adresleri yeniden dene
        islem += [(u, 'yeniden') for u, h in eski.items() if not kesin_mi(h)]
    islem = list({u: k for u, k in islem}.items())
    print('denenecek adres: %d\n' % len(islem))

    kaynak = dict(islem)
    olu, say = {}, defaultdict(lambda: [0, 0])
    calisan, gecici = set(), 0
    n = 0
    with cf.ThreadPoolExecutor(6) as ex:
        for u, hata in ex.map(dene, [u for u, _ in islem]):
            n += 1
            k = kaynak[u]
            if hata and kesin_mi(hata):
                olu[u] = hata
                say[k][1] += 1
            elif hata:
                gecici += 1          # baglanti hatasi: olu sayilmaz
            else:
                calisan.add(u)
                say[k][0] += 1
            if n % 100 == 0:
                print('  %d/%d' % (n, len(islem)))

    print('\n%-18s %8s %8s' % ('KAYNAK', 'calisan', 'olu'))
    t = [0, 0]
    for k, (a, b) in sorted(say.items(), key=lambda kv: -kv[1][1]):
        print('%-18s %8d %8d' % (k, a, b))
        t[0] += a
        t[1] += b
    print('%-18s %8d %8d' % ('TOPLAM', t[0], t[1]))

    # olu liste birikimli olmali: her tur sifirlanirsa eslestirme salinim yapar.
    # Ama bu turda acilan adres listeden cikar (gecmiste baglanti koptugu icin
    # yanlislikla olu yazilmis olabilir).
    dirilen = [u for u in calisan if u in eski]
    for u in dirilen:
        del eski[u]
    yeni = len([u for u in olu if u not in eski])
    eski.update(olu)
    olu = eski
    print('\n  bu turda yeni olu: %d   yeniden acilan: %d   baglanti hatasi (sayilmadi): %d'
          % (yeni, len(dirilen), gecici))
    print('  birikimli toplam: %d' % len(olu))
    json.dump(olu, open('analiz/olu_adresler.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    if olu:
        from collections import Counter
        print('\nolu adres sebepleri:')
        for s, c in Counter(olu.values()).most_common(8):
            print('   %-30s %d' % (s, c))
    print('\n-> analiz/olu_adresler.json  (%d adres)' % len(olu))
    print('Simdi:  python analiz/2_foto.py   (olu adresler havuzdan cikarilir)')


if __name__ == '__main__':
    main()
