# -*- coding: utf-8 -*-
"""Shopify kullanan bir markanin RESMI sitesinden guncel urun listesini ve fotograflarini
indirir, kayitlarla adlarina gore eslestirir ve 37_galeri.py icin galeri CSV'si yazar.

    python analiz/51_shopify_marka.py "<Marka>" https://www.marka.com [eslesme_esigi]

Cikti:
    kaynak/resmi_shop/<slug>.json                     sitenin guncel urun listesi
    analiz/guncel/resmi_shop/<slug>/<handle>/NN.*     ilk 5 fotograf (1200 px)
    analiz/guncel/<slug>_adaylar.txt                  kayit -> en yakin 3 urun
    analiz/guncel/<Marka>_shop_galeri.csv             galeri girdisi
"""
import sys, os, io, csv, re, json, unicodedata, time, urllib.request, concurrent.futures as cf

UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/130.0 Safari/537.36')}
BOS = set('ml gr g adet x ve icin icerikli for the and of with 1 2 3 5 10 15 20 30 40 50 60 75 80 100 150 200 250 300 400 500 spf pa'.split())


def sade(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def al(u, y):
    if os.path.exists(y) and os.path.getsize(y):
        return 1
    for n in range(4):
        try:
            v = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
            open(y, 'wb').write(v)
            return 1
        except Exception:
            time.sleep(2 * (n + 1))
    return 0


def main():
    marka, site = sys.argv[1], sys.argv[2].rstrip('/')
    esik = float(sys.argv[3]) if len(sys.argv) > 3 else 0.15
    slug = sade(marka)
    P = []
    for p in range(1, 10):
        j = json.load(urllib.request.urlopen(urllib.request.Request('%s/products.json?limit=250&page=%d' % (site, p), headers=UA), timeout=60))
        if not j['products']:
            break
        P += j['products']
        time.sleep(0.5)
    os.makedirs('kaynak/resmi_shop', exist_ok=True)
    json.dump({'site': site, 'products': P}, open('kaynak/resmi_shop/%s.json' % slug, 'w', encoding='utf-8'), ensure_ascii=False)
    mk = set(sade(marka).split('-'))
    kel = lambda s: set(w for w in sade(s).split('-') if w and w not in BOS and w not in mk)
    for x in P:
        x['_k'] = kel(x['title'] + ' ' + x['handle'])
    kayit = sorted([r for r in csv.DictReader(io.open('urunler.csv', encoding='utf-8-sig')) if r['marka'] == marka], key=lambda r: r['urun_adi'])
    isler, satir, rapor = [], [], []
    for r in kayit:
        a = kel(r['urun_adi'])
        puan = sorted(((len(a & x['_k']) / len(a | x['_k']) if a | x['_k'] else 0, i) for i, x in enumerate(P)), reverse=True)[:3]
        kl = []
        rapor.append('%s %s' % (r['urun_id'][:6], r['urun_adi'][:70]))
        for p_, i in puan:
            if p_ < esik:
                continue
            x = P[i]
            d = 'analiz/guncel/resmi_shop/%s/%s' % (slug, x['id'])
            os.makedirs(d, exist_ok=True)
            for n, im in enumerate(x['images'][:5]):
                u = im['src'] + ('&' if '?' in im['src'] else '?') + 'width=1200'
                isler.append((u, '%s/%02d%s' % (d, n, os.path.splitext(im['src'].split('?')[0])[1] or '.jpg')))
            kl.append('%.2f=%s' % (p_, d))
            rapor.append('     %.2f %s %s | %s' % (p_, x['id'], x['handle'][:70], 'stok' if any(v.get('available') for v in x['variants']) else 'STOK YOK'))
        satir.append([r['urun_id'], r['urun_adi']] + kl)
    with cf.ThreadPoolExecutor(6) as ex:
        n = sum(ex.map(lambda t: al(*t), isler))
    io.open('analiz/guncel/%s_adaylar.txt' % slug, 'w', encoding='utf-8').write('\n'.join(rapor) + '\n')
    cikti = 'analiz/guncel/%s_shop_galeri.csv' % re.sub(r'\W+', '', marka)
    csv.writer(io.open(cikti, 'w', encoding='utf-8-sig', newline='')).writerows([['urun_id', 'ad', 'k1', 'k2', 'k3']] + satir)
    print('%s: site urunu %d, kayit %d, indirilen %d/%d -> %s' % (marka, len(P), len(kayit), n, len(isler), cikti))


if __name__ == '__main__':
    main()
