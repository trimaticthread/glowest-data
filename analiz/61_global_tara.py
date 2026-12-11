# -*- coding: utf-8 -*-
"""Bekleyen (kalite sorunlu) kayitlari markanin global resmi Shopify magazasinda arar.
    python analiz/61_global_tara.py "<Marka>" https://site slug [kategori,kategori]
Girdi: analiz/guncel/_bekleyen_ana.csv (60_bekleyen_ana.py). Varsayilan kategoriler: kutulu,suslu,diger,zemin,kucuk
Cikti: kaynak/resmi_shop/<slug>.json, analiz/guncel/resmi_shop/<slug>/<id>/NN.*, analiz/guncel/<slug>_gt.png
Her kayit icin en yakin 3 urunun ilk 3 fotografi gosterilir; secim gozle yapilir.
"""
import sys, os, io, csv, re, json, time, urllib.request, importlib.util, concurrent.futures as cf
from PIL import Image, ImageDraw, ImageFont
spec = importlib.util.spec_from_file_location('y', os.path.join(os.path.dirname(__file__), '57_yabanci_shop.py'))
y = importlib.util.module_from_spec(spec); spec.loader.exec_module(y)
marka, site, slug = sys.argv[1], sys.argv[2].rstrip('/'), sys.argv[3]
kat = set((sys.argv[4] if len(sys.argv) > 4 else 'kutulu,suslu,diger,zemin,kucuk').split(','))
jy = 'kaynak/resmi_shop/%s.json' % slug
if not os.path.exists(jy):
    P = []
    for p in range(1, 20):
        j = json.load(urllib.request.urlopen(urllib.request.Request('%s/products.json?limit=250&page=%d' % (site, p), headers=y.UA), timeout=60))
        if not j['products']:
            break
        P += j['products']
        time.sleep(0.5)
    json.dump({'site': site, 'products': P}, open(jy, 'w', encoding='utf-8'), ensure_ascii=False)
P = [x for x in json.load(open(jy, encoding='utf-8'))['products'] if x.get('images') and not re.search(r'bundle|-set|kit|duo|trio|gift|sample|travel|mini|refill|value|routine|collection', x['handle'])]
mk = set(y.sade(marka).split('-'))
kel = lambda s: set(w for w in y.sade(s).split('-') if w and w not in y.BOS and w not in mk)
for x in P:
    x['_k'] = kel(x['title'] + ' ' + x['handle'])
K = [r for r in csv.DictReader(io.open('analiz/guncel/_bekleyen_ana.csv', encoding='utf-8-sig')) if r['marka'] == marka and r['kategori'] in kat]
isler, sayfa = [], []
for r in K:
    a = kel(r['ad'])
    sc = sorted(((len(a & x['_k']) / len(a | x['_k']) if a | x['_k'] else 0, i) for i, x in enumerate(P)), reverse=True)[:3]
    ad = []
    for p_, i in sc:
        if p_ < 0.2:
            continue
        x = P[i]
        d = 'analiz/guncel/resmi_shop/%s/%s' % (slug, x['id'])
        os.makedirs(d, exist_ok=True)
        fs = []
        for n, im in enumerate(x['images'][:3]):
            f = '%s/%02d%s' % (d, n, os.path.splitext(im['src'].split('?')[0])[1] or '.jpg')
            isler.append((im['src'] + ('&' if '?' in im['src'] else '?') + 'width=1600', f))
            fs.append(f)
        ad.append((x, fs))
    sayfa.append((r, ad))
with cf.ThreadPoolExecutor(8) as ex:
    list(ex.map(lambda t: y.al(*t), isler))
f = ImageFont.truetype('segoeuib.ttf', 12)
H = 170
t = Image.new('RGB', (230 + 9 * H, max(1, len(sayfa)) * (H + 30)), 'white')
d = ImageDraw.Draw(t)
for i, (r, ad) in enumerate(sayfa):
    Y = i * (H + 30)
    d.text((4, Y + 4), r['urun_id'][:6] + ' ' + r['kategori'], fill=(200, 0, 0), font=f)
    for j in range(0, min(len(r['ad']), 120), 30):
        d.text((4, Y + 20 + j // 30 * 14), r['ad'][j:j + 30], fill=(0, 0, 0), font=f)
    c = 0
    for x, fs in ad:
        for n, fp in enumerate(fs):
            try:
                im = Image.open(fp).convert('RGBA'); z = Image.new('RGBA', im.size, (255, 255, 255, 255)); z.alpha_composite(im)
                s = im.size; im = z.convert('RGB'); im.thumbnail((H - 6, H - 6))
            except Exception:
                continue
            X = 230 + c * H
            t.paste(im, (X + 3, Y + 3))
            d.text((X + 3, Y + H), '%s/%d %d' % (str(x['id'])[-5:], n, s[0]), fill=(0, 0, 160), font=f)
            d.text((X + 3, Y + H + 13), x['handle'][:26], fill=(80, 80, 80), font=f)
            c += 1
t.save('analiz/guncel/%s_gt.png' % slug)
print(marka, 'site', len(P), 'kayit', len(K))
