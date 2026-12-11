# -*- coding: utf-8 -*-
"""600 px altındaki fotoğrafları daha büyük kaynakla değiştirir (29.10).

    python analiz/95_kucuk_degistir.py
Girdi : analiz/guncel/_kucuk.json (k -> f, ad, marka ...), analiz/guncel/arastirma/kucuk/_secim.json
        k -> {"src": "...", "kaynak": "...", "url": "...", "img": "...", "not": "...", "tek_parca": true}
Dosya adı aynı kalır; _liste.csv'de kaynak/adres/not/boyut güncellenir. Kırpma 93 ile aynı (urun_kirp).
"""
import os, io, csv, json
import numpy as np
from PIL import Image
from scipy import ndimage

src = open('analiz/93_arastirma_teslim.py', encoding='utf-8').read()
ns = {}
exec(src[src.index('def urun_kirp'):src.index('def yaz')], {'np': np, 'Image': Image, 'ndimage': ndimage}, ns)
urun_kirp = ns['urun_kirp']
K = json.load(io.open('analiz/guncel/_kucuk.json', encoding='utf-8'))
S = json.load(io.open('analiz/guncel/arastirma/kucuk/_secim.json', encoding='utf-8'))
n = 0
for k, s in S.items():
    o = K[int(k)]
    im = urun_kirp(Image.open(s['src']), s.get('tek_parca', True))
    im.save(o['f'], 'JPEG', quality=92)
    kl, dosya = os.path.split(o['f'])
    lp = os.path.join(kl, '_liste.csv')
    with io.open(lp, encoding='utf-8-sig') as fh:
        rd = csv.DictReader(fh); alan = rd.fieldnames; L = list(rd)
    for x in L:
        if x['Dosya'] == dosya:
            x['Fotograf kaynagi'] = s['kaynak']
            x['Fotograf adresi'] = s.get('img', '')
            if s.get('url'): x['Urun sayfasi'] = s['url']
            x['Not'] = '29.10: küçük (%dx%d) fotoğraf daha büyük kaynakla değiştirildi. %s' % (tuple(o['s']) + (s.get('not', ''),))
            x['Boyut'] = '%dx%d' % im.size
    with io.open(lp, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=alan); w.writeheader(); w.writerows(L)
    n += 1
    print(k, o['marka'], '|', dosya, o['s'], '->', im.size, flush=True)
print('degisen', n)
