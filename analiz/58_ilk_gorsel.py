# -*- coding: utf-8 -*-
"""57_yabanci_shop.py ile kaydedilen site listesinden her TR disi kayit icin en yakin 5 urunun
YALNIZ ilk fotografini tam boy indirir (boy secenekli kopya sayfalarda bu genelde temiz ambalaj cekimidir).

    python analiz/58_ilk_gorsel.py "<Marka>" <slug>
-> analiz/guncel/resmi_shop/<slug>/<urun id>/00.*  (tam boy), analiz/guncel/<slug>_ilk_N.png
"""
import sys, os, io, csv, re, json, importlib.util, concurrent.futures as cf
from PIL import Image, ImageDraw, ImageFont
spec = importlib.util.spec_from_file_location('y', os.path.join(os.path.dirname(__file__), '57_yabanci_shop.py'))
y = importlib.util.module_from_spec(spec); spec.loader.exec_module(y)
marka, slug = sys.argv[1], sys.argv[2]
P = [x for x in json.load(open('kaynak/resmi_shop/%s.json' % slug, encoding='utf-8'))['products']
     if x.get('images') and not re.search(r'bundle|-set|kit|duo|trio|gift|sample|travel|mini|refill|value|routine|collection', x['handle'])]
mk = set(y.sade(marka).split('-'))
kel = lambda s: set(w for w in y.sade(s).split('-') if w and w not in y.BOS and w not in mk)
for x in P:
    x['_k'] = kel(x['title'] + ' ' + x['handle'])
satir = list(csv.DictReader(io.open('guncel-fotograflar/%s/_bekleyenler.csv' % re.sub(r'[\/:*?"<>|_]+', '-', marka).rstrip('.'), encoding='utf-8-sig')))
kayit = [r for r in satir if 'satılmıyor' in r['Neden bekliyor'] and 'Aynı ürün' not in r['Neden bekliyor']]
isler, sayfa = [], []
for r in kayit:
    a = kel(r['Uygulamadaki ad'])
    puan = sorted(((len(a & x['_k']) / len(a | x['_k']) if a | x['_k'] else 0, i) for i, x in enumerate(P)), reverse=True)[:5]
    ad = []
    for p_, i in puan:
        if p_ < 0.2:
            continue
        x = P[i]
        d = 'analiz/guncel/resmi_shop/%s/%s' % (slug, x['id'])
        os.makedirs(d, exist_ok=True)
        src = x['images'][0]['src']
        yol = '%s/00%s' % (d, os.path.splitext(src.split('?')[0])[1] or '.jpg')
        if os.path.exists(yol):
            try:
                if max(Image.open(yol).size) < 2000 and max(x['images'][0].get('width', 0), x['images'][0].get('height', 0)) > 1700:
                    os.remove(yol)
            except Exception:
                os.remove(yol)
        isler.append((src, yol))
        ad.append((x, yol))
    sayfa.append((r, ad))
with cf.ThreadPoolExecutor(8) as ex:
    n = sum(ex.map(lambda t: y.al(*t), isler))
f = ImageFont.truetype('segoeuib.ttf', 12)
H, SAY = 210, 10
for p in range(0, len(sayfa), SAY):
    par = sayfa[p:p + SAY]
    t = Image.new('RGB', (230 + 5 * H, len(par) * (H + 30)), 'white')
    d = ImageDraw.Draw(t)
    for i, (r, ad) in enumerate(par):
        Y = i * (H + 30)
        d.text((4, Y + 4), r['Ürün kimliği'][:6], fill=(200, 0, 0), font=f)
        a_ = r['Uygulamadaki ad']
        for j in range(0, min(len(a_), 140), 28):
            d.text((4, Y + 20 + j // 28 * 14), a_[j:j + 28], fill=(0, 0, 0), font=f)
        for c, (x, yol) in enumerate(ad):
            try:
                im = Image.open(yol).convert('RGBA'); z = Image.new('RGBA', im.size, (255, 255, 255, 255)); z.alpha_composite(im)
                s = im.size; im = z.convert('RGB'); im.thumbnail((H - 6, H - 6))
            except Exception:
                continue
            X = 230 + c * H
            t.paste(im, (X + 3, Y + 3))
            d.text((X + 3, Y + H), '%s %d' % (str(x['id'])[-5:], s[0]), fill=(0, 0, 160), font=f)
            d.text((X + 3, Y + H + 13), x['handle'][:30], fill=(80, 80, 80), font=f)
    t.save('analiz/guncel/%s_ilk_%d.png' % (slug, p // SAY + 1))
print('indirilen %d/%d sayfa %d' % (n, len(isler), -(-len(sayfa) // SAY)))
