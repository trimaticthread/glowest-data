# -*- coding: utf-8 -*-
"""Bulunan butun fotograflari indirir.

Iki cikti:
  fotograflar/<urun-adi>.webp  tam boy (en fazla 900px) - uygulamaya konacak olan
                               dosya adi urun adindan turetilir (adlandirma.py);
                               kimlik eslemesi analiz/foto_adlari.json
  analiz/kucukler.json         kucuk onizleme, base64 - HTML'e gomulur ki
                               panel her yerde (yayinlanan sayfada da) fotograf gostersin

Hotlink yok: dosyalar artik senin. Kaynak site urunu kaldirsa da kart bos kalmaz.

    python analiz/11_foto_indir.py            eksikleri indir
    python analiz/11_foto_indir.py --hepsi    hepsini yeniden indir
"""
import sys, os, io, json, base64, time
import urllib.request, urllib.error
import concurrent.futures as cf
sys.path.insert(0, 'analiz')
from ortak import load_catalog, load_csv
from adlandirma import harita
from PIL import Image

KLASOR = 'fotograflar'
KAYNAK_KAYIT = 'analiz/foto_kaynak.json'   # id -> indirildigi adres
TAM_BOY = 900
KUCUK_BOY = 132
UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/126.0 Safari/537.36'),
      'Accept': 'image/avif,image/webp,image/*,*/*;q=0.8'}


def indir(u):
    """403 alirsa adresin kendi sitesini Referer gostererek tekrar dener.

    Bazi marka siteleri (yves-rocher gibi) yabanci Referer'li istekleri
    reddediyor; bu olmadan adres panelde var gorunup kart bos kaliyordu."""
    try:
        r = urllib.request.Request(u, headers=UA)
        f = urllib.request.urlopen(r, timeout=30)
    except urllib.error.HTTPError as e:
        if e.code not in (401, 403):
            raise
        b = dict(UA)
        try:
            b['Referer'] = 'https://' + u.split('/')[2] + '/'
        except Exception:
            pass
        b.update({'Sec-Fetch-Dest': 'image', 'Sec-Fetch-Mode': 'no-cors',
                  'Sec-Fetch-Site': 'same-origin'})
        f = urllib.request.urlopen(urllib.request.Request(u, headers=b), timeout=30)
    with f:
        return f.read(8000000)


ONCEKI = {}
ADLAR = {}   # urun_id -> 'urun-adi.webp'


def isle(is_):
    pid, url = is_
    yol = os.path.join(KLASOR, ADLAR.get(pid, pid + '.webp'))
    # aday degistiyse eski dosya bayattir, yeniden indir
    tazele = ONCEKI.get(pid) != url
    if os.path.exists(yol) and not tazele and '--hepsi' not in sys.argv:
        try:
            im = Image.open(yol)
            im.load()
            return pid, kucult(im), None
        except Exception:
            pass
    try:
        # gecici ag/SSL hatalari (yogun paralel indirmede oluyor) yuzunden
        # kart bos kalmasin: iki kez daha dene
        for deneme in range(3):
            try:
                ham = indir(url)
                break
            except Exception:
                if deneme == 2:
                    raise
                time.sleep(1.5 * (deneme + 1))
        im = Image.open(io.BytesIO(ham))
        im.load()
        if im.mode in ('RGBA', 'LA', 'P'):
            zemin = Image.new('RGB', im.size, (255, 255, 255))
            im = im.convert('RGBA')
            zemin.paste(im, mask=im.split()[-1])
            im = zemin
        else:
            im = im.convert('RGB')
        im.thumbnail((TAM_BOY, TAM_BOY), Image.LANCZOS)
        im.save(yol, 'WEBP', quality=82, method=4)
        return pid, kucult(im), None
    except Exception as e:
        return pid, None, str(e)[:60]


def kucult(im):
    k = im.copy()
    k.thumbnail((KUCUK_BOY, KUCUK_BOY), Image.LANCZOS)
    tampon = io.BytesIO()
    k.save(tampon, 'WEBP', quality=70, method=4)
    return base64.b64encode(tampon.getvalue()).decode('ascii')


def main():
    os.makedirs(KLASOR, exist_ok=True)
    cat = load_catalog()
    rows = {r['urun_id']: r for r in load_csv()}
    # dosyalar urun adiyla saklanir; kimlik <-> ad eslesmesi disariya yazilir
    global ADLAR
    try:
        temiz = json.load(open('analiz/katalog_temiz.json', encoding='utf-8'))
    except Exception:
        temiz = cat
    ADLAR = harita(temiz)
    # panel ve uygulama katalog_temiz'i kullaniyor; kopya olarak birlestirilmis
    # kayitlar icin dosya indirmek bosuna yer kapliyordu
    cat = temiz
    json.dump(ADLAR, open('analiz/foto_adlari.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    yeni = {x['id']: x for x in json.load(open('analiz/yeni_fotograflar.json', encoding='utf-8'))}

    isler = []
    for p in cat:
        u = (rows.get(p['id'], {}).get('yeni_fotograf_adresi') or '').strip()
        if not u and p['id'] in yeni:
            u = yeni[p['id']]['foto']
        if u:
            isler.append((p['id'], u))
    print('indirilecek fotograf: %d\n' % len(isler))

    global ONCEKI
    try:
        ONCEKI = json.load(open(KAYNAK_KAYIT, encoding='utf-8'))
    except Exception:
        ONCEKI = {}
    bayat = sum(1 for pid, u in isler if pid in ONCEKI and ONCEKI[pid] != u)
    if bayat:
        print('adresi degismis (bayat) dosya: %d -> yeniden indirilecek\n' % bayat)

    kucukler, hata = {}, {}
    n = 0
    with cf.ThreadPoolExecutor(14) as ex:
        for pid, k, h in ex.map(isle, isler):
            n += 1
            if k:
                kucukler[pid] = k
            else:
                hata[pid] = h
            if n % 100 == 0 or n == len(isler):
                print('  %d/%d  basarili %d  hata %d' % (n, len(isler), len(kucukler), len(hata)))

    json.dump(kucukler, open('analiz/kucukler.json', 'w', encoding='utf-8'), separators=(',', ':'))
    json.dump({pid: u for pid, u in isler if pid in kucukler},
              open(KAYNAK_KAYIT, 'w', encoding='utf-8'), ensure_ascii=False)
    # artik hicbir adayda olmayan dosyalari sil
    gecerli = {ADLAR.get(pid, pid + '.webp') for pid, _ in isler}
    silinen = 0
    for f in os.listdir(KLASOR):
        if f not in gecerli:
            os.remove(os.path.join(KLASOR, f)); silinen += 1
    if silinen:
        print('artik kullanilmayan %d dosya silindi' % silinen)
    boy = sum(os.path.getsize(os.path.join(KLASOR, f)) for f in os.listdir(KLASOR))
    kb = os.path.getsize('analiz/kucukler.json')
    print('\nindirilen      : %d' % len(kucukler))
    print('basarisiz      : %d' % len(hata))
    print('%s/       : %.0f MB  (%d dosya)' % (KLASOR, boy / 1048576, len(os.listdir(KLASOR))))
    print('kucukler.json  : %.1f MB  (HTML icine gomulecek)' % (kb / 1048576))
    if hata:
        from collections import Counter
        print('\nhata sebepleri:')
        for s, c in Counter(hata.values()).most_common(6):
            print('   %-46s %d' % (s, c))
        json.dump(hata, open('analiz/foto_hatalari.json', 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
