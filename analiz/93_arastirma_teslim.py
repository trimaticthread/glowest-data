# -*- coding: utf-8 -*-
"""29.10 gece araştırması: hazır olmayan ürünlere bulunan fotoğrafları ana sete işler.

    python analiz/93_arastirma_teslim.py
Girdi : analiz/guncel/arastirma/_teslim.json  — [{"i": 43, "src": "analiz/guncel/arastirma/gemini/43.png", "gemini": true,
                                                  "kaynak": "Trendyol (Frankly resmi mağaza)", "url": "...", "raf": "...", "not": "..."}]
        analiz/guncel/_arastirma_120.json      — i -> [durum, neden, kimlik, "Marka | Ürün adı"]
Uygulama ürünü: guncel-fotograflar/<Marka>/<ad>.jpg + _liste.csv satırı, _bekleyenler.csv'den çıkar.
Bizim bulduğumuz ürün (kimlik yok): yeni-urunler/<Marka>/<ad>.jpg + _liste.csv (YENI-<marka>-NN), Olmayan_Urunler.xlsx'ten satır silinir.
Kırpma 87_gece_teslim ile aynı: beyaz zemin, ürün sınırı, kare tuval %8 pay, 700 px altı Real-ESRGAN 2x.
Sonra: 60 -> 64 -> 82 -> 66 -> 66b -> 90 -> 91 -> 67 --zip
"""
import os, io, sys, csv, json, re, glob, importlib.util
import numpy as np
import openpyxl
from PIL import Image
from scipy import ndimage

A = 'analiz/guncel/arastirma'
YASAK = re.compile(r'[\\/:*?"<>|]+')
D = json.load(io.open('analiz/guncel/_arastirma_120.json', encoding='utf-8'))
T = json.load(io.open(A + '/_teslim.json', encoding='utf-8'))
if len(sys.argv) > 1:                               # yalnız verilen sıra numaraları: python analiz/93_arastirma_teslim.py 4 99
    T = [t for t in T if str(t['i']) in sys.argv[1:]]
sp = importlib.util.spec_from_file_location('r80', 'analiz/80_rembg_isle.py')
r80 = importlib.util.module_from_spec(sp); sp.loader.exec_module(r80)
OL = r'C:/Users/Trimatic/Desktop/GlowGuide_Rapor/4_olmayan_urunler/Olmayan_Urunler.xlsx'


def urun_kirp(im, tek_parca):
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    k = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    bg = np.percentile(k, 35, axis=0)
    if bg.min() >= 205 and bg.max() - bg.min() <= 20:
        a = np.clip(a * (255.0 / bg), 0, 255)
    a = a.astype(np.int16)
    acik = a.min(axis=2) > 250
    lab, _ = ndimage.label(acik)
    kenar = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    zemin = np.isin(lab, kenar[kenar > 0])
    a[zemin] = 255
    dolu = ndimage.binary_opening(~zemin, iterations=1)
    if tek_parca:
        lab, n = ndimage.label(ndimage.binary_dilation(dolu, iterations=10))
        if n:
            boy = ndimage.sum(dolu, lab, range(1, n + 1))
            dolu = dolu & (lab == int(np.argmax(boy)) + 1)
            a[~ndimage.binary_dilation(dolu, iterations=3)] = 255     # ürün dışında kalan rozet/yazı parçaları kırpma çerçevesine girse de silinir
    ys, xs = np.where(dolu)
    u = Image.fromarray(a.astype(np.uint8)).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    pay = int(max(u.size) * 0.08); k = max(u.size) + 2 * pay
    t = Image.new('RGB', (k, k), (255, 255, 255)); t.paste(u, ((k - u.width) // 2, (k - u.height) // 2))
    return t


def yaz(p, alan, satir):
    with io.open(p, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=alan, extrasaction='ignore'); w.writeheader(); w.writerows(satir)


def oku(p):
    if not os.path.exists(p): return None, []
    with io.open(p, encoding='utf-8-sig') as fh:
        r = csv.DictReader(fh); return r.fieldnames, list(r)


ALAN = ['Dosya', 'Uygulamadaki ad', 'Raftaki adi (Turkiye)', 'Fotograf kaynagi', 'Fotograf adresi', 'Urun sayfasi', 'Urun kimligi', 'Not', 'Boyut']
olw = openpyxl.load_workbook(OL); ols = olw.active; ol_sil = []
n = 0
for t in T:
    durum, neden, kim, ad_ = D[str(t['i'])]
    if durum != 'EVET': continue
    m, ad = ad_.split(' | ', 1)
    im = urun_kirp(Image.open(t['src']), t.get('tek_parca', t.get('gemini', False)))   # set ürünleri (iki parça) için tek_parca: false
    if max(im.size) < 700:
        im = r80.buyut2(im)
    hedef = re.sub(r'\s+', ' ', YASAK.sub('-', ad).strip(' .'))[:150] + '.jpg'
    kay = t['kaynak'] + (' (Gemini ile formata çevrildi)' if t.get('gemini') else '')
    notu = t.get('not') or ('Kaynak fotoğraftaki süs/kutu/rozet Gemini ile kaldırıldı; etiket orijinalle karşılaştırıldı' if t.get('gemini')
                            else 'Mağaza/marka fotoğrafı, beyaz zemine kırpıldı')
    notu = '29.10 gece araştırması | ' + notu
    if kim:                                         # uygulamadaki ürün
        kl = os.path.join('guncel-fotograflar', YASAK.sub('-', m))
        os.makedirs(kl, exist_ok=True)
        im.save(os.path.join(kl, hedef), 'JPEG', quality=92)
        alan, L = oku(os.path.join(kl, '_liste.csv')); alan = alan or ALAN
        L = [x for x in L if x['Urun kimligi'] != kim] + [{
            'Dosya': hedef, 'Uygulamadaki ad': ad, 'Raftaki adi (Turkiye)': t.get('raf', ''), 'Fotograf kaynagi': kay,
            'Fotograf adresi': t.get('img', ''), 'Urun sayfasi': t.get('url', ''), 'Urun kimligi': kim, 'Not': notu, 'Boyut': '%dx%d' % im.size}]
        yaz(os.path.join(kl, '_liste.csv'), alan, L)
        alan, B = oku(os.path.join(kl, '_bekleyenler.csv'))
        if alan: yaz(os.path.join(kl, '_bekleyenler.csv'), alan, [x for x in B if x['Ürün kimliği'] != kim])
    else:                                           # bizim bulduğumuz ürün
        kl = os.path.join('yeni-urunler', m)
        os.makedirs(kl, exist_ok=True)
        hedef = re.sub(r'\s+', ' ', YASAK.sub('-', ad).strip(' .'))[:150] + '.jpg'
        im.save(os.path.join(kl, hedef), 'JPEG', quality=92)
        alan, L = oku(os.path.join(kl, '_liste.csv')); alan = alan or ALAN
        L = [x for x in L if x['Uygulamadaki ad'] != ad]
        no = max([int(x['Urun kimligi'].rsplit('-', 1)[1]) for x in L if re.match(r'YENI-.*-\d+$', x['Urun kimligi'])] + [0]) + 1
        yk = 'YENI-%s-%02d' % (re.sub(r'[^a-z0-9]', '', m.lower()), no)
        L.append({'Dosya': hedef, 'Uygulamadaki ad': ad, 'Raftaki adi (Turkiye)': t.get('raf', ad), 'Fotograf kaynagi': kay,
                  'Fotograf adresi': t.get('img', ''), 'Urun sayfasi': t.get('url', ''), 'Urun kimligi': yk,
                  'Not': (t.get('tur', '') + ' | ' if t.get('tur') else '') + notu, 'Boyut': '%dx%d' % im.size})
        yaz(os.path.join(kl, '_liste.csv'), alan, L)
        for r in ols.iter_rows(min_row=4):
            if r[2].value == ad: ol_sil.append(r[0].row)
    n += 1
    print(m, '|', hedef, im.size, 'gemini' if t.get('gemini') else 'dogrudan', flush=True)
for row in sorted(set(ol_sil), reverse=True):
    ols.delete_rows(row)
if ol_sil: olw.save(OL)
print('teslim', n)
