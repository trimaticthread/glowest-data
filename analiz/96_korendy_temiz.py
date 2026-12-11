# -*- coding: utf-8 -*-
"""Korendy filigranlı fotoğrafı, doğrulanmış ürünlerde filigransız kaynakla değiştirir (29.10).

    python analiz/96_korendy_temiz.py
Girdi : analiz/guncel/_korendy_kalan.json            n -> marka, ad, f (ana setteki fotoğraf)
        analiz/guncel/arastirma/kor2/_dogrulama.json  n -> karar (yalnız SATILIYOR olanlar işlenir)
        analiz/guncel/arastirma/kor2/_secim.json      n -> {"src", "kaynak", "img", "url", "not", "tek_parca"}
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
A = 'analiz/guncel/arastirma/kor2/'
L = json.load(io.open('analiz/guncel/_korendy_kalan.json', encoding='utf-8'))
D = {str(d['n']): d for d in json.load(io.open(A + '_dogrulama.json', encoding='utf-8'))}
S = json.load(io.open(A + '_secim.json', encoding='utf-8'))
n_ = 0
for k, s in S.items():
    if D[k]['karar'] != 'SATILIYOR':
        print('ATLA (satılmıyor)', k); continue
    o = L[int(k)]
    im = Image.open(s['src'])
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); b = Image.new('RGBA', im.size, (255, 255, 255, 255)); b.alpha_composite(im); im = b
    im = urun_kirp(im.convert('RGB'), s.get('tek_parca', True))
    im.save(o['f'], 'JPEG', quality=92)
    kl, dosya = os.path.split(o['f'])
    lp = os.path.join(kl, '_liste.csv')
    with io.open(lp, encoding='utf-8-sig') as fh:
        rd = csv.DictReader(fh); alan = rd.fieldnames; L2 = list(rd)
    for x in L2:
        if x['Dosya'] == dosya:
            x['Fotograf kaynagi'] = s['kaynak']
            x['Fotograf adresi'] = s.get('img', '')
            if s.get('url'): x['Urun sayfasi'] = s['url']
            x['Not'] = '29.10: Korendy filigranlı fotoğraf filigransız kaynakla değiştirildi (ürün TR satışı doğrulandı: %s). %s' % (D[k]['dayanak'], s.get('not', ''))
            x['Boyut'] = '%dx%d' % im.size
    with io.open(lp, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=alan); w.writeheader(); w.writerows(L2)
    n_ += 1
    print(k, o['marka'], '|', dosya, '->', im.size, flush=True)
print('degisen', n_)
