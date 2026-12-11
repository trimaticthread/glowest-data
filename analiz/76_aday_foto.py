# -*- coding: utf-8 -*-
"""Yeni marka adaylarinin magaza fotograflarini indirir ve secim icin numarali bir kontak sayfasi cizer.

    python analiz/76_aday_foto.py "<Marka>" [suzgec-regex] [korendy-vendor-regex]
Girdi: analiz/guncel/yeni_marka/sayfa/<marka>.json (75_magaza_sayfa.py) + varsa analiz/guncel/yeni_marka/<marka>/ek_foto.json
       ([{"etiket":..,"adres":..}] tarayicidan bulunan baska fotograflar)
Cikti: analiz/guncel/yeni_marka/<marka>/aday/<no>.jpg, _aday.json (no -> magaza, ad, adres, foto, boyut), _kontak_N.jpg
Kapsam disi (72_kapsam kesin) ve stokta olmayan ilanlar atlanir.
"""
import sys, os, io, re, json, urllib.request, importlib.util
from PIL import Image, ImageDraw, ImageFont

s = importlib.util.spec_from_file_location('m72', 'analiz/72_kapsam.py')
m72 = importlib.util.module_from_spec(s)
s.loader.exec_module(m72)
marka = sys.argv[1]
suz = re.compile(sys.argv[2], re.I) if len(sys.argv) > 2 else None
sl = re.sub(r'[^a-z0-9]+', '-', m72.sade(marka)).strip('-')
kok = 'analiz/guncel/yeni_marka/%s' % sl
os.makedirs(kok + '/aday', exist_ok=True)
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'}
il = json.load(open('analiz/guncel/yeni_marka/sayfa/%s.json' % sl, encoding='utf-8'))
kor = 'kaynak/guncel_2026-10-25/korendy_products.json'
dk = re.compile(sys.argv[3]) if len(sys.argv) > 3 else None   # Korendy vendor deseni (verilmezse marka adi)
for p in json.load(open(kor, encoding='utf-8'))['products']:
    if (dk.search(p['vendor']) if dk else m72.sade(p['vendor']).replace(' ', '') == m72.sade(marka).replace(' ', '')):
        il.append({'magaza': 'Korendy', 'adres': 'https://www.korendy.com.tr/products/' + p['handle'], 'ad': p['title'],
                   'stok': 'InStock' if any(v.get('available') for v in p['variants']) else 'OutOfStock',
                   'gorseller': [i['src'] for i in p['images'][:3]]})
ek = kok + '/ek_foto.json'
if os.path.exists(ek):
    il += [{'magaza': x.get('magaza', 'ek'), 'adres': x.get('sayfa', ''), 'ad': x['etiket'], 'stok': 'InStock', 'gorseller': [x['adres']]}
           for x in json.load(open(ek, encoding='utf-8'))]
kayit, n = {}, 0
for x in il:
    if x['stok'] != 'InStock':
        continue
    k = m72.kapsam(x['ad'])
    if k and k[1] == 'kesin':
        continue
    if suz and not suz.search(x['ad']):
        continue
    for g in x['gorseller'][:3]:
        n += 1
        f = '%s/aday/%03d.jpg' % (kok, n)
        try:
            if not os.path.exists(f):
                b = urllib.request.urlopen(urllib.request.Request(g, headers=UA), timeout=40).read()
                Image.open(io.BytesIO(b)).convert('RGB').save(f, quality=95)
            w, h = Image.open(f).size
        except Exception as e:
            n -= 1
            continue
        kayit['%03d' % n] = {'magaza': x['magaza'], 'ad': x['ad'], 'sayfa': x['adres'], 'foto': f, 'adres': g, 'boyut': '%dx%d' % (w, h)}
json.dump(kayit, open(kok + '/_aday.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fn = ImageFont.truetype('segoeui.ttf', 12)
fb = ImageFont.truetype('segoeuib.ttf', 13)
K = list(kayit.items())
S, H = 6, 220
for p in range(0, len(K), 36):
    par = K[p:p + 36]
    t = Image.new('RGB', (S * H, -(-len(par) // S) * (H + 34)), (160, 160, 160))
    c = ImageDraw.Draw(t)
    for i, (no, x) in enumerate(par):
        X, Y = (i % S) * H, (i // S) * (H + 34)
        im = Image.open(x['foto'])
        im.thumbnail((H - 6, H - 6))
        t.paste(im, (X + 3, Y + 3))
        c.text((X + 4, Y + H - 2), '%s %s %s' % (no, x['magaza'][:4], x['boyut']), fill=(120, 0, 0), font=fb)
        c.text((X + 4, Y + H + 14), x['ad'].replace(marka, '').strip()[:34], fill=(0, 0, 0), font=fn)
    t.save('%s/_kontak_%d.jpg' % (kok, p // 36 + 1))
print(marka, 'aday foto', len(kayit), '-> %s/_kontak_*.jpg' % kok)
