# -*- coding: utf-8 -*-
"""Gece işi (27.10.2026): "Uygun fotoğraf yok" uygulama ürünlerinden bulunanları ana sete (guncel-fotograflar) işler.

    python analiz/87_gece_teslim.py
İki kaynak:
  - Doğrudan: Trendyol'da bulunan, zaten formata uyan (beyaz zemin, tek ürün, kutusuz) fotoğraf  -> gece/secim.json 'teslim'
  - Gemini : Trendyol fotoğrafı Gemini'de formata çevrildi, ekrandan yakalandı, orijinalle karşılaştırılıp A notu aldı
             -> gece/gemini_log.txt (n, yakalama kimliği, not; yalnız A'lar teslim, B/C/X teslim edilmez)
Her ürün için: beyaz zemin + ürün sınırına kırpma (Gemini'de en büyük parça = ürün; üstte/altta kalan reklam yazısı atılır)
-> kare tuval, %8 pay -> 700 px altıysa Real-ESRGAN 2x (ekran kartı varsa onda) -> guncel-fotograflar/<Marka>/<ad>.jpg,
_liste.csv'ye satır eklenir, _bekleyenler.csv'den satır çıkarılır. Sonra: 60 -> 64 -> 82 -> 66 -> 66b -> 67.
"""
import os, io, csv, json, glob, re, importlib.util
import numpy as np
from PIL import Image
from scipy import ndimage

G = 'analiz/guncel/gece'
YK = 'analiz/guncel/gece/gemini_yakalama'           # Gemini ekran yakalamalarının kalıcı kopyası (oturum klasörü silinse de)
TR = os.path.expanduser('~/.claude/projects/C--Users-Trimatic-Desktop-glowestguide/4369bcfb-8578-4855-8679-f56257068ab3/tool-results')
YASAK = re.compile(r'[\\/:*?"<>|]+')
L = json.load(open('analiz/guncel/_g7_liste.json', encoding='utf-8'))
# tur: (aday dosyası, foto klasörü, seçim, Gemini kaydı) — 2. tur: kısaltılmış sorgularla yeni adaylar
TUR = [('ty_aday.json', 'ty', 'secim.json', 'gemini_log.txt'), ('ty_aday2f.json', 'ty2', 'secim2.json', 'gemini_log2.txt'),
       ('resmi_aday.json', 'resmi', 'secim3.json', 'gemini_log3.txt'),   # 3. tur: markaların kendi mağaza akışları (88_resmi_aday.py)
       ('parti5_aday.json', 'parti5', 'parti5_secim.json', 'parti5_log.txt')]   # 28.10: elde kalan mağaza fotoğrafları, kullanıcı Gemini'de çevirdi
BT = {r['Ürün kimliği']: r for r in csv.DictReader(io.open('analiz/guncel/_sistem_karsilastirma.csv', encoding='utf-8-sig'))}
CIKAR = {59}                                   # elle kontrolde ürün emin değil

sp = importlib.util.spec_from_file_location('r80', 'analiz/80_rembg_isle.py')
r80 = importlib.util.module_from_spec(sp); sp.loader.exec_module(r80)


def urun_kirp(im, tek_parca):
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    k = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    bg = np.percentile(k, 35, axis=0)
    if bg.min() >= 205 and bg.max() - bg.min() <= 20:      # açık gri/krem stüdyo zemini: seviye ayarıyla saf beyaza (38_teslim ile aynı)
        a = np.clip(a * (255.0 / bg), 0, 255)
    a = a.astype(np.int16)
    acik = a.min(axis=2) > 250                  # beyaz kapak/şişe kenarı (~245) zemin sayılmasın: yalnız kenara bağlı saf beyaz
    lab, _ = ndimage.label(acik)
    kenar = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    zemin = np.isin(lab, kenar[kenar > 0])
    a[zemin] = 255
    dolu = ndimage.binary_opening(~zemin, iterations=1)
    if tek_parca:                               # yazı satırları ayrı parça kalır, ürün tek büyük parça
        lab, n = ndimage.label(ndimage.binary_dilation(dolu, iterations=10))
        if n:
            boy = ndimage.sum(dolu, lab, range(1, n + 1))
            dolu = dolu & (lab == int(np.argmax(boy)) + 1)
    ys, xs = np.where(dolu)
    u = Image.fromarray(a.astype(np.uint8)).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    pay = int(max(u.size) * 0.08); k = max(u.size) + 2 * pay
    t = Image.new('RGB', (k, k), (255, 255, 255)); t.paste(u, ((k - u.width) // 2, (k - u.height) // 2))
    return t


ALT_YAZI = {'Yoğun Nemlendirici Hyaluronik Asit Krem'}   # Gemini altta reklam satırı bıraktı: en uzun dolu satır bloğu tutulur

sp2 = importlib.util.spec_from_file_location('h89', 'analiz/89_hibrit.py')
h89 = importlib.util.module_from_spec(sp2); sp2.loader.exec_module(h89)
HIB = os.path.join(G, 'hibrit'); os.makedirs(HIB, exist_ok=True)

isler = []
for ti, (ad_d, kl, sec, log) in enumerate(TUR):
    if not os.path.exists(G + '/' + sec): continue
    A = {k['n']: k for k in json.load(open(G + '/' + ad_d, encoding='utf-8'))}
    S = json.load(open(G + '/' + sec))
    for n, v in S['teslim'].items():
        n = int(n)
        if n in CIKAR: continue
        isler.append((n, '%s/%s/%03d_%s.jpg' % (G, kl, n, v), A[n]['aday'][int(v[0])], int(v[2]), False))
    son = {}                                    # aynı ürün tekrar denendiyse son satır geçerli
    for s in io.open(G + '/' + log, encoding='utf-8'):
        p = s.split()
        if len(p) >= 3:
            son[int(p[0])] = p
    for n, p in son.items():
        v = S['gemini'][str(n)]
        gy = (glob.glob(os.path.join(YK, '*' + p[1] + '.png')) + glob.glob(os.path.join(TR, '*' + p[1] + '.png')))[0] if p[1] != '-' else None
        if ti >= 2 and gy and p[2] in ('A', 'H') and 'hibrit yok' not in ' '.join(p[3:]):
            # 3. tur: Gemini'nin temiz zemini + orijinal etiket pikselleri (89_hibrit.py); yazıyı bozduğu (H) ürünler de böyle kurtarılır
            im, hata = h89.birlestir('%s/%s/%03d_%s.jpg' % (G, kl, n, v), gy)
            if im is not None:
                hy = os.path.join(HIB, '%03d.jpg' % n); im.save(hy, quality=95); gy = hy
            elif p[2] == 'H':
                print('hibrit tutmadı, teslim yok:', n, round(hata, 1)); continue
        if gy and p[2] in ('A', 'H'):
            isler.append((n, gy, A[n]['aday'][int(v[0])], int(v[2]), True))


def alt_yazi_at(im):
    a = np.asarray(im); r = np.where((a.min(2) < 240).any(1))[0]
    bl, s0, p0 = [], r[0], r[0]
    for i in r[1:]:
        if i - p0 > 8: bl.append((s0, p0)); s0 = i
        p0 = i
    bl.append((s0, p0)); y0, y1 = max(bl, key=lambda b: b[1] - b[0])
    xs = np.where((a[y0:y1 + 1].min(2) < 240).any(0))[0]
    u = im.crop((xs[0], y0, xs[-1] + 1, y1 + 1)); pay = int(max(u.size) * 0.08); k = max(u.size) + 2 * pay
    t = Image.new('RGB', (k, k), (255, 255, 255)); t.paste(u, ((k - u.width) // 2, (k - u.height) // 2))
    return t

ESKI = {}                                       # ürün kimliği -> _liste.csv'de şu an yazan dosya adı(ları)
for lp in glob.glob('guncel-fotograflar/*/_liste.csv'):
    for r in csv.DictReader(io.open(lp, encoding='utf-8-sig')):
        ESKI.setdefault(r['Urun kimligi'], set()).add(r['Dosya'])

ek = {}
for n, f, ad_, j, gem in isler:
    k = L[n]; b = BT[k['i']]; ad = b['Uygulamadaki ad'].strip(); m = b['Marka']
    im = urun_kirp(Image.open(f), gem)
    if ad in ALT_YAZI:
        im = alt_yazi_at(im)
    if max(im.size) < 700:
        im = r80.buyut2(im)
    hedef = re.sub(r'\s+', ' ', YASAK.sub('-', ad).strip(' .'))[:150] + '.jpg'
    for eski in glob.glob(os.path.join('guncel-fotograflar', m, '*.jpg')):     # aynı ürünün eski adla kalmış kopyası (ad 1.5% -> 1,5% gibi değişince)
        if eski != os.path.join('guncel-fotograflar', m, hedef) and os.path.basename(eski) in ESKI.get(k['i'], ()):
            os.remove(eski)
    im.save(os.path.join('guncel-fotograflar', m, hedef), 'JPEG', quality=92)
    ek.setdefault(m, []).append({
        'Dosya': hedef, 'Uygulamadaki ad': ad, 'Raftaki adi (Turkiye)': ad_['ad'].split(' | ', 1)[-1],
        'Fotograf kaynagi': (ad_.get('kaynak') or ('Markanın resmi sitesi' if ad_['url'].startswith('shopify:') else 'Trendyol')) + (' (Gemini ile formata çevrildi)' if gem else ''),
        'Fotograf adresi': ad_['img'][j].replace('/mnresize/400/-/', '/'), 'Urun sayfasi': '' if ad_['url'].startswith('shopify:') else ad_['url'], 'Urun kimligi': k['i'],
        'Not': ('Kaynak fotoğraftaki kutu/süs/reklam yazısı Gemini ile kaldırıldı; etiket orijinalle karşılaştırıldı' if gem
                else 'Markanın resmi sitesindeki fotoğraf, açık gri zemin beyaza çekildi' if ad_['url'].startswith('shopify:')
                else 'Trendyol ilanındaki temiz fotoğraf (27.10 gece taraması)'),
        'Boyut': '%dx%d' % im.size})
    print(m, '|', hedef, im.size, 'gemini' if gem else 'dogrudan', flush=True)

for m, satir in ek.items():
    p = 'guncel-fotograflar/%s/_liste.csv' % m
    alan, eski = list(satir[0]), []                 # markanın ilk teslimi: liste yok
    if os.path.exists(p):
        with io.open(p, encoding='utf-8-sig') as fh:
            r = csv.DictReader(fh); alan = r.fieldnames; eski = list(r)
    ids = {s['Urun kimligi'] for s in satir}
    eski = [e for e in eski if e['Urun kimligi'] not in ids] + satir
    with io.open(p, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=alan, extrasaction='ignore'); w.writeheader(); w.writerows(eski)
    pb = 'guncel-fotograflar/%s/_bekleyenler.csv' % m
    with io.open(pb, encoding='utf-8-sig') as fh:
        r = csv.DictReader(fh); alan = r.fieldnames; kal = [e for e in r if e['Ürün kimliği'] not in ids]
    with io.open(pb, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=alan); w.writeheader(); w.writerows(kal)
print('teslim', sum(len(v) for v in ek.values()), 'urun,', len(ek), 'marka')
