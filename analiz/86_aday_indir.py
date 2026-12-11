# -*- coding: utf-8 -*-
"""Gece işi (27.10.2026): "Uygun fotoğraf yok" ürünleri için Trendyol aday ilanlarının fotoğraflarını indirir, temizlik
puanı verir ve elle seçim için kontak sayfaları kurar.

    python analiz/86_aday_indir.py [aday dosyası] [foto klasörü] [kontak öneki]   # varsayılan: ty_aday.json ty kontak
Girdi : analiz/guncel/gece/ty_aday.json (tarayıcıda Trendyol aramasıyla toplandı: n, q, aday[{sc, ad, url, img[]}])
        analiz/guncel/_g7_liste.json (n -> ürün kimliği, marka, sorgu, diskteki eski kaynak)
Çıktı : analiz/guncel/gece/ty/<n>_<aday>_<foto>.jpg, gece/puan.json, gece/kontak_XX.jpg (ürün başına en iyi 5 aday foto)
Puan  : kenar bandının beyazlığı (zemin beyaz mı) + kenara değen ürün yok (kesik değil) + tek büyük parça (kutu/ikinci nesne yok).
"""
import os, io, sys, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

G = 'analiz/guncel/gece'
AD, KL, KP = (sys.argv[1:4] + ['ty_aday.json', 'ty', 'kontak'][len(sys.argv) - 1:])[:3]
os.makedirs(G + '/' + KL, exist_ok=True)
A = json.load(open(G + '/' + AD, encoding='utf-8'))
L = json.load(open('analiz/guncel/_g7_liste.json', encoding='utf-8'))


def tam(u):                                     # mnresize/400/-/ kaldırılınca özgün boyut gelir
    return u.replace('/mnresize/400/-/', '/') if '/mnresize/' in u else u


isler = []
for k in A:
    for a, ad in enumerate(k['aday']):
        for j, u in enumerate(ad['img'][: (8 if a == 0 else 3)]):
            isler.append(('%s/%s/%03d_%d_%d.jpg' % (G, KL, k['n'], a, j), tam(u)))


def al(x):
    f, u = x
    if os.path.exists(f) and os.path.getsize(f) > 2000:
        return 1
    try:
        r = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Referer': 'https://www.trendyol.com/'})
        v = urllib.request.urlopen(r, timeout=40).read()
        if len(v) < 2000: return 0
        open(f, 'wb').write(v)
        return 1
    except Exception:
        return 0


with ThreadPoolExecutor(8) as ex:
    ok = sum(ex.map(al, isler))
print('indirilen', ok, '/', len(isler), flush=True)


def puan(f):
    try:
        im = Image.open(f).convert('RGB'); im.thumbnail((400, 400)); a = np.asarray(im).astype(int)
    except Exception:
        return -1
    h, w, _ = a.shape; b = max(3, int(min(h, w) * 0.04))
    acik = a.min(2) > 235
    kenar = np.concatenate([acik[:b].ravel(), acik[-b:].ravel(), acik[:, :b].ravel(), acik[:, -b:].ravel()]).mean()
    dolu = ~acik
    lab, n = ndimage.label(ndimage.binary_opening(dolu, iterations=2))
    if n == 0:
        return 0
    boy = np.sort(ndimage.sum(dolu, lab, range(1, n + 1)))[::-1]
    tek = 1.0 if len(boy) == 1 or boy[1] < 0.06 * boy[0] else 0.4      # ikinci büyük parça: kutu / ikinci nesne
    dokun = 1.0 if kenar > 0.97 else 0.5
    renkli = (np.abs(a[..., 0] - a[..., 2]) + np.abs(a[..., 1] - a[..., 2]))[acik].mean() if acik.any() else 99
    return round(kenar * tek * dokun * (1.0 if renkli < 6 else 0.7), 3)


P = {}
for k in A:
    for a, ad in enumerate(k['aday']):
        for j in range(8 if a == 0 else 3):
            f = '%s/%s/%03d_%d_%d.jpg' % (G, KL, k['n'], a, j)
            if os.path.exists(f):
                P[f] = puan(f)
json.dump(P, open(G + '/puan.json', 'w'), indent=0)

# kontak sayfaları: 6 ürün x en iyi 5 foto
F = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 14); FB = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 15)
C = 230
urunler = [k for k in A if k['aday']]
for s in range(0, len(urunler), 6):
    grup = urunler[s:s + 6]
    sh = Image.new('RGB', (5 * (C + 6) + 6, len(grup) * (C + 62)), (215, 215, 215)); d = ImageDraw.Draw(sh)
    for r, k in enumerate(grup):
        Y = r * (C + 62)
        d.text((6, Y + 2), '#%d  %s' % (k['n'], k['q'][:80]), font=FB, fill=(120, 20, 120))
        fs = sorted([f for f in P if f.startswith('%s/%s/%03d_' % (G, KL, k['n'])) and P[f] >= 0], key=lambda f: -P[f])[:5]   # açılamayan (webp/html) atlanır
        for c, f in enumerate(fs):
            im = Image.open(f).convert('RGB'); im.thumbnail((C, C)); X = 6 + c * (C + 6)
            sh.paste(Image.new('RGB', (C, C), 'white'), (X, Y + 22)); sh.paste(im, (X + (C - im.width) // 2, Y + 22 + (C - im.height) // 2))
            a_ = int(f.split('_')[-2]); ad = k['aday'][a_]['ad']
            d.text((X, Y + 24 + C), '%s  p%.2f  %s' % (os.path.basename(f)[4:-4], P[f], ad[:22]), font=F, fill=(0, 0, 0))
            d.text((X, Y + 40 + C), ad[22:52], font=F, fill=(60, 60, 60))
    sh.save('%s/%s_%02d.jpg' % (G, KP, s // 6), quality=82)
print('urun', len(urunler), 'kontak', (len(urunler) + 5) // 6)
