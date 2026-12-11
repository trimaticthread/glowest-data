# -*- coding: utf-8 -*-
"""Elle eslenen kayitlar icin galeri CSV'si yazar (37_galeri.py girdisi).

    python analiz/45_elle_galeri.py <Marka> <esleme.txt>

esleme.txt satiri:  <urun_id ilk 6> <kaynak> [<kaynak> ...]
    kaynak: G<gratis id>   -> analiz/guncel/kore_gratis/<id> (yoksa site haritasindaki ilk fotograf indirilir)
            K<korendy handle> -> Korendy fotograflari indirilir
"""
import sys, os, io, csv, json, re, urllib.request, importlib.util

UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/130.0 Safari/537.36')}


def al(u, y):
    if os.path.exists(y) and os.path.getsize(y):
        return
    import time
    for n in range(5):
        try:
            veri = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read(); open(y, 'wb').write(veri)
            return
        except Exception as e:
            hata = e
            time.sleep(2 * (n + 1))
    print('  ! indirilemedi', u[-60:], hata)


def main():
    marka, esleme = sys.argv[1], sys.argv[2]
    kayit = {r['urun_id'][:6]: r for r in csv.DictReader(io.open('urunler.csv', encoding='utf-8-sig')) if r['marka'] == marka}
    K = {x['handle']: x for x in json.load(open('kaynak/guncel_2026-10-19/korendy_products.json', encoding='utf-8'))['products']}
    spec = importlib.util.spec_from_file_location('m40', 'analiz/40_marka_kaynak.py')
    m40 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m40)
    harita = {loc.split('-p-')[1]: imgs for mg, loc, slug, imgs in m40.magazalar() if mg == 'Gratis' and '-p-' in loc}
    import unicodedata
    mk = set(re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFKD', marka).encode('ascii', 'ignore').decode().lower()).split())
    def kelimeler(t):
        t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
        return set(w for w in re.sub(r'[^a-z0-9]+', ' ', t).split() if w not in mk and not w.isdigit() and w not in ('ml', 'gr', 'g', 'spf', 'pa', 've', 'icin'))
    desen = m40.marka_deseni(marka)
    diger = [(mg, loc, kelimeler(slug.replace('-', ' ')), imgs) for mg, loc, slug, imgs in m40.magazalar()
             if mg not in ('Gratis', 'Watsons') and imgs and desen.search(slug)]
    rows = [['urun_id', 'ad', 'k1', 'k2', 'k3', 'k4', 'k5', 'k6']]
    for l in io.open(esleme, encoding='utf-8'):
        p = l.split()
        if not p or p[0].startswith('#'):
            continue
        r = kayit[p[0]]
        kl = []
        for s in p[1:]:
            if s[0] == 'G':
                d = 'analiz/guncel/kore_gratis/' + s[1:]
                if not (os.path.isdir(d) and os.listdir(d)):
                    os.makedirs(d, exist_ok=True)
                    for i, u in enumerate(harita.get(s[1:], [])[:3]):
                        al(u, '%s/%02d_harita.jpg' % (d, i))
                kl.append('G%s=%s' % (s[-4:], d))
            else:
                h = s[1:]; h = h if h in K else [x for x in K if x.startswith(h)][0]; d = 'analiz/guncel/kore_korendy/' + h[:60]
                os.makedirs(d, exist_ok=True)
                for i, im in enumerate(K[h]['images'][:5]):
                    al(im['src'], '%s/%02d%s' % (d, i, os.path.splitext(im['src'].split('?')[0])[1]))
                kl.append('K=' + d)
        # diger magazalar (Rossmann, eczaneler): adi en cok ortusen 2 ilan
        a = kelimeler(r['urun_adi'])
        puan = sorted(((len(a & k) / len(a | k), i) for i, (mg, loc, k, imgs) in enumerate(diger) if a | k), reverse=True)
        for p_, i in puan[:2]:
            if p_ < 0.3:
                break
            mg, loc, k, imgs = diger[i]
            d = 'analiz/guncel/kore_magaza/' + re.sub(r'\W+', '-', loc.rstrip('/').split('/')[-1])[:70]
            os.makedirs(d, exist_ok=True)
            for j, u in enumerate(imgs[:3]):
                al(u.replace('-K.', '-B.'), '%s/%02d%s' % (d, j, os.path.splitext(u.split('?')[0])[1][:5] or '.jpg'))
            kl.append('%s=%s' % (mg[:4], d))
        rows.append([r['urun_id'], r['urun_adi']] + kl)
    cikti = 'analiz/guncel/%s_elle_galeri.csv' % re.sub(r'\W+', '', marka)
    csv.writer(io.open(cikti, 'w', encoding='utf-8-sig', newline='')).writerows(rows)
    print('->', cikti, len(rows) - 1)


if __name__ == '__main__':
    main()
