# -*- coding: utf-8 -*-
"""Turkiye'de satilmayan kayitlar icin markanin yurt disi RESMI Shopify sitesinden aday fotograf toplar.

    python analiz/57_yabanci_shop.py "<Marka>" https://www.site.com [slug]

Girdi: guncel-fotograflar/<Marka>/_bekleyenler.csv icinde "Turkiye'de satilmiyor" diye isaretli kayitlar.
Cikti:
    kaynak/resmi_shop/<slug>.json                       sitenin urun listesi (46_kore_secim.py S kaynagi)
    analiz/guncel/resmi_shop/<slug>/<urun id>/NN.*      en yakin 2 urunun ilk 3 fotografi
    analiz/guncel/<slug>_yabanci.txt                    kayit -> adaylar
    analiz/guncel/<slug>_yabanci_N.png                  kontrol sayfalari
"""
import sys, os, io, csv, re, json, time, unicodedata, urllib.request, concurrent.futures as cf
from PIL import Image, ImageDraw, ImageFont

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'}
BOS = set('ml oz fl g gr the and for with of a in 1 2 3 5 10 15 20 30 50 75 100 125 150 200 spf pa discontinued old new formula skin face'.split())


def sade(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def al(u, y):
    if os.path.exists(y) and os.path.getsize(y):
        return 1
    for n in range(4):
        try:
            v = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
            if v:
                open(y, 'wb').write(v)
                return 1
        except Exception:
            time.sleep(2 * (n + 1))
    return 0


def main():
    marka, site = sys.argv[1], sys.argv[2].rstrip('/')
    slug = sys.argv[3] if len(sys.argv) > 3 else sade(marka) + '-yd'
    jy = 'kaynak/resmi_shop/%s.json' % slug
    if os.path.exists(jy):
        P = json.load(open(jy, encoding='utf-8'))['products']
    else:
        P = []
        for p in range(1, 40):
            j = json.load(urllib.request.urlopen(urllib.request.Request('%s/products.json?limit=250&page=%d' % (site, p), headers=UA), timeout=60))
            if not j['products']:
                break
            P += j['products']
            time.sleep(0.5)
        json.dump({'site': site, 'products': P}, open(jy, 'w', encoding='utf-8'), ensure_ascii=False)
    mk = set(sade(marka).split('-'))
    kel = lambda s: set(w for w in sade(s).split('-') if w and w not in BOS and w not in mk)
    P = [x for x in P if x.get('images') and not re.search(r'bundle|set|kit|duo|trio|gift|sample|travel|mini|refill|value', x['handle'])]
    for x in P:
        x['_k'] = kel(x['title'] + ' ' + x['handle'])
    satir = list(csv.DictReader(io.open('guncel-fotograflar/%s/_bekleyenler.csv' % re.sub(r'[\/:*?"<>|_]+', '-', marka).rstrip('.'), encoding='utf-8-sig')))
    kayit = [r for r in satir if 'satılmıyor' in r['Neden bekliyor'] and 'Aynı ürün' not in r['Neden bekliyor']]
    isler, rapor, sayfa = [], [], []
    for r in kayit:
        a = kel(r['Uygulamadaki ad'])
        puan = sorted(((len(a & x['_k']) / len(a | x['_k']) if a | x['_k'] else 0, i) for i, x in enumerate(P)), reverse=True)[:2]
        rapor.append('%s %s' % (r['Ürün kimliği'][:6], r['Uygulamadaki ad'][:80]))
        ad = []
        for p_, i in puan:
            if p_ < 0.2:
                continue
            x = P[i]
            d = 'analiz/guncel/resmi_shop/%s/%s' % (slug, x['id'])
            os.makedirs(d, exist_ok=True)
            fs = []
            for n, im in enumerate(x['images'][:3]):
                ext = os.path.splitext(im['src'].split('?')[0])[1] or '.jpg'
                y = '%s/%02d%s' % (d, n, ext)
                isler.append((im['src'] + ('&' if '?' in im['src'] else '?') + 'width=1600', y))
                fs.append(y)
            ad.append((x, fs))
            rapor.append('     %.2f %s %s | %s' % (p_, x['id'], x['handle'][:70], 'stok' if any(v.get('available') for v in x['variants']) else 'STOK YOK'))
        sayfa.append((r, ad))
    with cf.ThreadPoolExecutor(8) as ex:
        n = sum(ex.map(lambda t: al(*t), isler))
    io.open('analiz/guncel/%s_yabanci.txt' % slug, 'w', encoding='utf-8').write('\n'.join(rapor) + '\n')
    f = ImageFont.truetype('segoeuib.ttf', 13)
    H, SAY = 170, 12
    for p in range(0, len(sayfa), SAY):
        par = sayfa[p:p + SAY]
        t = Image.new('RGB', (260 + 6 * H, len(par) * (H + 18)), 'white')
        d = ImageDraw.Draw(t)
        for i, (r, ad) in enumerate(par):
            y = i * (H + 18)
            d.text((4, y + 4), r['Ürün kimliği'][:6], fill=(200, 0, 0), font=f)
            ad_ = r['Uygulamadaki ad']
            for j in range(0, min(len(ad_), 120), 30):
                d.text((4, y + 22 + j // 30 * 15), ad_[j:j + 30], fill=(0, 0, 0), font=f)
            c = 0
            for x, fs in ad:
                for k, y_ in enumerate(fs):
                    try:
                        im = Image.open(y_)
                        im = im.convert('RGBA')
                        z = Image.new('RGBA', im.size, (255, 255, 255, 255))
                        z.alpha_composite(im)
                        im = z.convert('RGB')
                        im.thumbnail((H - 6, H - 6))
                    except Exception:
                        continue
                    X = 260 + c * H
                    t.paste(im, (X + 3, y + 3))
                    d.text((X + 3, y + H), '%s/%02d %s' % (str(x['id'])[-5:], k, x['handle'][:14]), fill=(0, 0, 160), font=f)
                    c += 1
        t.save('analiz/guncel/%s_yabanci_%d.png' % (slug, p // SAY + 1))
    print('%s: site urunu %d, TR disi kayit %d, indirilen %d/%d, sayfa %d' % (marka, len(P), len(kayit), n, len(isler), -(-len(sayfa) // SAY)))


if __name__ == '__main__':
    main()
