# -*- coding: utf-8 -*-
"""Google Gorseller'den gelen DOGRUDAN gorsel adreslerini adaya cevirir.

Girdi: analiz/gorsel_bulgu.txt  -> her satir "urun_id url1 [url2 url3 ...]"
       Adresler sirayla denenir, ilk acilan ve yeterli boyutta olan alinir.
Cikti: analiz/google_adaylari.json   (22_birlestir.py ana listeye katar)
       analiz/gorsel_basarisiz.json  (hicbir adresi acilmayan urunler)

Kaynak sinirlamasi yok - amac fotografi bulup panele koymak.
"""
import sys, os, io, json, urllib.request, urllib.error
import concurrent.futures as cf
sys.path.insert(0, 'analiz')

GIRDI = 'analiz/gorsel_bulgu.txt'
CIKTI = 'analiz/google_adaylari.json'
BASARISIZ = 'analiz/gorsel_basarisiz.json'
UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'),
      'Accept': 'image/avif,image/webp,image/*,*/*;q=0.8',
      'Referer': 'https://www.google.com/'}


def temizle(u):
    return (u.replace(chr(92) + 'u003d', '=')
             .replace(chr(92) + 'u0026', '&')
             .replace(chr(92) + '/', '/').strip())


def basliklar(url, kendi_sitesi=False):
    b = dict(UA)
    if kendi_sitesi:
        # Bazi marka siteleri (yves-rocher gibi) yabanci Referer'i 403 ile keser.
        try:
            b['Referer'] = 'https://' + url.split('/')[2] + '/'
        except Exception:
            pass
        b.update({'Sec-Fetch-Dest': 'image', 'Sec-Fetch-Mode': 'no-cors',
                  'Sec-Fetch-Site': 'same-origin'})
    return b


def tek(url):
    # Baglanti hatasinda (SSL koptu, zaman asimi) iki kez daha dene; sunucunun
    # verdigi cevap (HTTP hatasi, gorsel olmayan icerik) ise tekrar denenmez.
    import time
    for i in range(3):
        try:
            return _tek(url)
        except urllib.error.HTTPError:
            return None
        except Exception:
            time.sleep(1.5 * (i + 1))
    return None


def _tek(url):
    """Gorseli dener; baglanti hatasini yukari firlatir, digerlerinde None."""
    try:
        r = urllib.request.Request(url, headers=basliklar(url))
        f = urllib.request.urlopen(r, timeout=25)
    except urllib.error.HTTPError as e:
        if e.code not in (401, 403):
            raise
        r = urllib.request.Request(url, headers=basliklar(url, True))
        f = urllib.request.urlopen(r, timeout=25)
    with f:
        tur = f.headers.get('Content-Type', '')
        ham = f.read(6000000)
    try:
        if 'image' not in tur.lower() or len(ham) < 4000:
            return None
        from PIL import Image
        im = Image.open(io.BytesIO(ham))
        im.load()
        # Sise/tup fotograflari dar ve uzun olur (orn. 140x345). Kisa kenara
        # sabit esik koymak bunlari eliyordu; uzun kenar yeterince buyukse ve
        # kisa kenar kullanilabilir olcudeyse fotograf kabul edilir.
        if max(im.size) < 300 or min(im.size) < 100:
            return None
        return {'foto': url, 'bayt': len(ham), 'boyut': '%dx%d' % im.size}
    except Exception:
        return None


# Ayni fotografin ikiden fazla urune dusmesini istemiyoruz (22_birlestir de
# ayni siniri uygular). Secim asamasinda dolu adresleri atlayip siradakini
# denemek, urunun bos kalmasindan iyidir.
DOLU = set()


def dene(t):
    """Acilan TUM adresleri sirayla dondurur; hangisinin kullanilacagina
    ana dongu karar verir (ayni adres baska bir urune gitmis olabilir)."""
    pid, urller = t
    calisan = []
    for u in urller:
        r = tek(u)
        if r:
            calisan.append(r)
        if len(calisan) >= 3:
            break
    return pid, calisan


def main():
    if not os.path.exists(GIRDI):
        print('%s yok' % GIRDI); return 1
    cat = {p['id']: p for p in json.load(open('analiz/katalog_temiz.json', encoding='utf-8'))}

    # Gozle reddedilen adresler (13_red.py) burada da gecerli olmali; yoksa
    # reddedilen fotograf aday listesinden tekrar geri gelir.
    try:
        ham_red = json.load(open('analiz/red_listesi.json', encoding='utf-8'))
    except Exception:
        ham_red = {}
    RED = {}
    for pid, v in ham_red.items():
        RED[pid] = set([v] if isinstance(v, str) else v)

    # Ayni urun icin birden fazla satir olabilir (farkli turlarda bulunan
    # adresler). Hepsi sirayla denenecek listede birikir - ilk acilan alinir.
    havuz, sira, elle = {}, [], set()
    girdiler = [x for x in ('analiz/elle_bulgu.txt', GIRDI) if os.path.exists(x)]
    for kaynak_yol in girdiler:
      for satir in io.open(kaynak_yol, encoding='utf-8'):
        p = satir.split()
        if len(p) < 2:
            continue
        urller = [temizle(x) for x in p[1:] if x.startswith('http')]
        if not urller:
            continue
        if p[0] not in havuz:
            havuz[p[0]] = []
            sira.append(p[0])
        if kaynak_yol != GIRDI:
            elle.add(p[0])
        for u in urller:
            if u not in havuz[p[0]]:
                havuz[p[0]].append(u)
    isler = []
    for pid in sira:
        red = RED.get(pid, ())
        kalan = [u for u in havuz[pid] if u not in red][:6]
        if kalan:
            isler.append((pid, kalan))
    print('denenecek urun: %d  (toplam adres %d, reddedilen atlandi)'
          % (len(isler), sum(len(v) for _, v in isler)))

    from collections import Counter
    sayac = Counter(x['foto'] for x in
                    json.load(open('analiz/yeni_fotograflar.json', encoding='utf-8')))
    DOLU.update(u for u, n in sayac.items() if n >= 2)
    kullanilan = set()

    sonuc, olmayan, n = {}, [], 0
    with cf.ThreadPoolExecutor(6) as ex:
        for pid, calisan in ex.map(dene, isler):
            n += 1
            if not calisan:
                olmayan.append(pid)
            else:
                # once hic kullanilmamis adresi al; hepsi doluysa ilkini kullan
                secim = next((r for r in calisan
                              if r['foto'] not in kullanilan and r['foto'] not in DOLU),
                             calisan[0])
                sonuc[pid] = secim
                kullanilan.add(secim['foto'])
            if n % 50 == 0 or n == len(isler):
                print('  %d/%d  alinan %d  acilmayan %d'
                      % (n, len(isler), len(sonuc), len(olmayan)))

    try:
        eski = json.load(open(CIKTI, encoding='utf-8'))
    except Exception:
        eski = []
    varolan = {x['id']: x for x in eski}

    yeni_sayi, tazelenen = 0, 0
    for pid, r in sonuc.items():
        p = cat.get(pid)
        if not p:
            continue
        alan = r['foto'].split('/')[2].replace('www.', '')
        kayit = {'id': pid, 'marka': p['brand'], 'ad': p['name'],
                 'guven': 'GOOGLE', 'puan': 0.0, 'kaynak': alan, 'katman': 4,
                 'kaynak_ad': r['boyut'], 'kaynak_tam_ad': alan + ' - ' + r['boyut'],
                 'foto': r['foto'], 'urun_url': r['foto']}
        var = varolan.get(pid)
        if var is None:
            eski.append(kayit)
            varolan[pid] = kayit
            yeni_sayi += 1
        elif var['foto'] != r['foto']:
            # onceki adres calismamis olmali - yenisiyle degistir
            var.update(kayit)
            tazelenen += 1
    eski.sort(key=lambda x: (x['marka'], x['ad']))
    json.dump(eski, open(CIKTI, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(sorted(olmayan), open(BASARISIZ, 'w', encoding='utf-8'), indent=1)

    print('\nyeni aday      : %d  (tazelenen %d)' % (yeni_sayi, tazelenen))
    print('acilmayan urun : %d  -> %s' % (len(olmayan), BASARISIZ))
    print('toplam Google adayi: %d' % len(eski))
    print('-> %s' % CIKTI)


if __name__ == '__main__':
    sys.exit(main() or 0)
