# -*- coding: utf-8 -*-
"""Korendy filigranlı fotoğrafları markanın kendi mağazasındaki filigransız fotoğrafla değiştirir (29.10 gece).

    python analiz/94_korendy_degistir.py            (hepsi)   |   python analiz/94_korendy_degistir.py 25 38   (yalnız bunlar)
Girdi : analiz/guncel/_korendy_liste.json          k -> marka, dosya (ana setteki fotoğraf), kimlikler
        analiz/guncel/arastirma/_marka_eslesme.json k -> marka mağazası eşleşmesi (alan, handle, başlık, görsel adresleri)
        analiz/guncel/arastirma/_korendy_secim.json k -> seçilen görsel ("mk_1" = K<k>/mk_1.jpg)
Dosya adı aynı kalır (raporlar ve zip aynı yolu kullanır); _liste.csv'deki satırların kaynak/adres/not alanları güncellenir.
Kırpma 93 ile aynı (urun_kirp). Sonra: 64 -> 66 -> 66b -> 90 -> 91 -> 67 --zip
"""
import os, io, sys, csv, json, importlib.util
from PIL import Image

A = 'analiz/guncel/arastirma'
U = json.load(io.open('analiz/guncel/_korendy_liste.json', encoding='utf-8'))
R = json.load(io.open(A + '/_marka_eslesme.json', encoding='utf-8'))
S = json.load(io.open(A + '/_korendy_secim.json', encoding='utf-8'))
sp = importlib.util.spec_from_file_location('t93', 'analiz/93_arastirma_teslim.py')
src = open('analiz/93_arastirma_teslim.py', encoding='utf-8').read()
ns = {}
exec(src[src.index('def urun_kirp'):src.index('def yaz')], {'np': __import__('numpy'), 'Image': Image, 'ndimage': __import__('scipy.ndimage', fromlist=['x'])}, ns)
urun_kirp = ns['urun_kirp']
sp = importlib.util.spec_from_file_location('r80', 'analiz/80_rembg_isle.py')
r80 = importlib.util.module_from_spec(sp); sp.loader.exec_module(r80)

isler = [k for k in S if len(sys.argv) < 2 or k in sys.argv[1:]]
n = 0
for k in isler:
    o = U[int(k)]; r = R[k]; sec = S[k]
    kl = os.path.join('guncel-fotograflar', o['marka'])
    if not os.path.exists(os.path.join(kl, o['dosya'])):
        kl = os.path.join('yeni-urunler', o['marka'])
    hedef = os.path.join(kl, o['dosya'])
    if not os.path.exists(hedef):
        print('YOK', hedef); continue
    im = urun_kirp(Image.open(os.path.join(A, 'K' + k, sec + '.jpg')), True)
    if max(im.size) < 700:
        im = r80.buyut2(im)
    im.save(hedef, 'JPEG', quality=92)
    url = ('https://%s/%s' % (r['alan'], r['handle'][3:]) if r['handle'].startswith('../')      # cafe24 mağazası
           else 'https://%s/products/%s' % (r['alan'], r['handle']))
    lp = os.path.join(kl, '_liste.csv')
    with io.open(lp, encoding='utf-8-sig') as fh:
        rd = csv.DictReader(fh); alan = rd.fieldnames; L = list(rd)
    for x in L:
        if x['Dosya'] == o['dosya']:
            x['Fotograf kaynagi'] = 'Markanın resmi sitesi (%s)' % r['alan']
            sira = int(sec.rsplit('_', 1)[1]) - 1 if sec.rsplit('_', 1)[-1].isdigit() and '_' in sec else 0   # mk_2 / rb_mk_2 -> 2. görsel
            x['Fotograf adresi'] = r['img'][min(sira, len(r['img']) - 1)].split('?')[0]
            if sec.startswith('rb'):
                x['Not'] = ''                                                                          # aşağıda yazılır
            x['Urun sayfasi'] = url
            x['Not'] = ('29.10 gece: Korendy filigranlı fotoğraf markanın kendi mağazasındaki filigransız fotoğrafla değiştirildi (%s)' % r['baslik']
                        + ('; renkli zemin ve yansıma arka plan silme (rembg) ile beyaza alındı' if sec.startswith('rb') else ''))
            x['Boyut'] = '%dx%d' % im.size
    with io.open(lp, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=alan); w.writeheader(); w.writerows(L)
    n += 1
    print(o['marka'], '|', o['dosya'], im.size, flush=True)
print('degisen', n)
