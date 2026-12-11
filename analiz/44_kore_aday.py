# -*- coding: utf-8 -*-
"""Bir markanin her kaydi icin Turkiye magazalarindaki en yakin ilanlari bulur,
fotograflarini indirir ve 37_galeri.py icin galeri CSV'si yazar.

Kaynaklar: Korendy (guncel products.json), Gratis / Rossmann / Watsons site
haritalari ve eczane site haritalari (40_marka_kaynak.py ile ayni liste).

    python analiz/44_kore_aday.py "JUMISO" "jumiso"
        2. arguman: Korendy 'vendor' alani icin duzenli ifade (buyuk/kucuk harf duyarsiz)

Cikti:
    analiz/guncel/<marka>/adaylar.json   her kayit icin aday ilanlar (etiket -> baslik, adres)
    analiz/guncel/<Marka>_galeri.csv     37_galeri.py girdisi
Watsons gorselleri tarayici disinda acilmadigi icin indirilmez, yalniz listelenir.
"""
import sys, os, io, csv, re, json, unicodedata, importlib.util, urllib.request, concurrent.futures as cf

UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/130.0 Safari/537.36')}
ADAY = 4
GORSEL = 3
# ad eslesmesinde sayilmayan genel kelimeler
BOS = set('ml gr g adet x ve icin icerikli for the and of with yuz cilt bakim 1 2 10 15 20 30 40 50 60 70 80 100 120 150 200 250 300 400 500 '
          'spf pa'.split())
CEVIRI = {'tonik': 'toner', 'serumu': 'serum', 'kremi': 'cream', 'krem': 'cream', 'gunes': 'sun', 'maskesi': 'mask',
          'maske': 'mask', 'temizleme': 'cleansing', 'kopugu': 'foam', 'yagi': 'oil', 'jel': 'gel', 'goz': 'eye',
          'ped': 'pad', 'pedi': 'pad', 'esans': 'essence', 'ampul': 'ampoule', 'ampulu': 'ampoule', 'sut': 'milk',
          'sutu': 'milk', 'pirinc': 'rice', 'yesil': 'green', 'cay': 'tea', 'hyaluronik': 'hyaluronic',
          'hyaluronic': 'hyaluronic', 'asit': 'acid', 'asitli': 'acid', 'centella': 'centella', 'sivisi': 'fluid'}


def sade(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def kelimeler(s, marka):
    k = set()
    for w in sade(s).split('-'):
        w = CEVIRI.get(w, w)
        if w and w not in BOS and w not in marka:
            k.add(w)
    return k


def mod40():
    spec = importlib.util.spec_from_file_location('m40', os.path.join(os.path.dirname(__file__), '40_marka_kaynak.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def indir(t):
    u, yol = t
    if os.path.exists(yol) and os.path.getsize(yol):
        return 1
    for _ in range(3):
        try:
            veri = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read(); open(yol, 'wb').write(veri)
            return 1
        except Exception:
            pass
    return 0


def main():
    marka, vendor = sys.argv[1], sys.argv[2]
    m40 = mod40()
    desen = m40.marka_deseni(marka)
    mk = set(sade(marka).split('-'))
    ilanlar = []
    for magaza, loc, slug, imgs in m40.magazalar():
        if desen.search(slug):
            ilanlar.append({'magaza': magaza, 'adres': loc, 'baslik': re.sub(r'-p-\d+$', '', slug).replace('-', ' '),
                            'fotolar': imgs[:GORSEL]})
    for x in json.load(open('kaynak/guncel_2026-10-19/korendy_products.json', encoding='utf-8'))['products']:
        if re.search(vendor, x.get('vendor', ''), re.I):
            ilanlar.append({'magaza': 'Korendy', 'adres': 'https://www.korendy.com.tr/products/' + x['handle'],
                            'baslik': x['title'], 'stok': any(v.get('available') for v in x['variants']),
                            'fotolar': [i['src'] for i in x['images'][:GORSEL]]})
    for il in ilanlar:
        il['k'] = kelimeler(il['baslik'], mk)
    kayit = [r for r in csv.DictReader(io.open('urunler.csv', encoding='utf-8-sig')) if r['marka'] == marka]
    kok = os.path.join('analiz', 'guncel', sade(marka))
    isler, satirlar, adaylar = [], [], {}
    for r in sorted(kayit, key=lambda r: r['urun_adi']):
        a = kelimeler(r['urun_adi'], mk)
        puan = sorted(((len(a & il['k']) / len(a | il['k']) if a | il['k'] else 0, i) for i, il in enumerate(ilanlar)),
                      reverse=True)
        sec, kl = [], []
        for p, i in puan:
            if p < 0.15 or len(sec) == ADAY:
                break
            il = ilanlar[i]
            etiket = '%s%d' % (il['magaza'][0], len(sec) + 1)
            sec.append({'etiket': etiket, 'puan': round(p, 2), 'magaza': il['magaza'], 'baslik': il['baslik'],
                        'adres': il['adres'], 'stok': il.get('stok'), 'fotolar': il['fotolar']})
            if il['magaza'] == 'Watsons':
                continue
            d = os.path.join(kok, r['urun_id'][:6], etiket)
            os.makedirs(d, exist_ok=True)
            for n, u in enumerate([x.replace('-K.', '-B.') for x in il['fotolar']]):
                isler.append((u, os.path.join(d, '%02d%s' % (n, os.path.splitext(u.split('?')[0])[1][:5] or '.jpg'))))
            kl.append('%s=%s' % (etiket, d))
        adaylar[r['urun_id']] = {'ad': r['urun_adi'], 'adaylar': sec}
        satirlar.append([r['urun_id'], r['urun_adi']] + kl)
    n = 0
    if os.environ.get('INDIR'):
        with cf.ThreadPoolExecutor(8) as ex:
            n = sum(ex.map(indir, isler))
    os.makedirs(kok, exist_ok=True)
    json.dump(adaylar, open(os.path.join(kok, 'adaylar.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    cikti = os.path.join('analiz', 'guncel', '%s_galeri.csv' % re.sub(r'\W+', '', marka))
    w = csv.writer(io.open(cikti, 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['urun_id', 'ad'] + ['k%d' % i for i in range(1, ADAY + 1)])
    w.writerows(satirlar)
    print('ilan', len(ilanlar), 'kayit', len(kayit), 'indirilen', n, '/', len(isler), '->', cikti)
    for pid, v in adaylar.items():
        print('%s %-55s' % (pid[:6], v['ad'][:55]))
        for s in v['adaylar']:
            print('     %s %.2f %-9s %s%s' % (s['etiket'], s['puan'], s['magaza'][:9], s['baslik'][:95],
                                          '' if s['stok'] in (None, True) else ' [STOK YOK]'))


if __name__ == '__main__':
    main()
