# -*- coding: utf-8 -*-
"""Teslim edilen tum fotograflari ad, konum ve format bakimindan denetler.

    python analiz/63_teslim_denetim.py        -> analiz/guncel/_teslim_denetim.csv (yalniz sorunlu satirlar)
                                                 analiz/guncel/_denetim_sayfa_N.png (tum fotograflar, adlariyla)

Ad / konum:
  KAYIT_YOK      _liste'deki urun kimligi urunler.csv'de yok
  MARKA_FARKLI   urun baska markanin klasorunde
  AD_FARKLI      _liste'deki uygulamadaki ad urunler.csv'deki addan farkli
  DOSYA_YOK      _liste'de yazan dosya klasorde yok
  FAZLA_DOSYA    klasorde _liste'de olmayan jpg var
  AYNI_DOSYA     iki farkli urun ayni dosya adina yaziliyor (biri digerini ezer)
  IKI_KEZ        ayni urun _liste'de iki kez
  HEM_BEKLEYEN   urun hem teslim hem _bekleyenler'de
Format:
  KARE_DEGIL, ZEMIN (kose / kenar seridi saf beyaz degil), KENAR (urun cerceveye degiyor),
  KUCUK (urunun uzun kenari 400 px'ten az)
"""
import os, io, re, csv, glob, collections
from PIL import Image, ImageChops, ImageDraw, ImageFont

U = {r['urun_id']: r for r in csv.DictReader(io.open('urunler.csv', encoding='utf-8-sig'))}
sad = lambda m: re.sub(r'[\/:*?"<>|_]+', '-', m).rstrip('.')
MARKA = {sad(r['marka']): r['marka'] for r in U.values()}
sorun, kart = [], []
for d in sorted(glob.glob('guncel-fotograflar/*/')):
    kl = os.path.basename(os.path.dirname(d))
    yol = os.path.join(d, '_liste.csv')
    if not os.path.exists(yol):
        continue
    L = list(csv.DictReader(io.open(yol, encoding='utf-8-sig')))
    B = set()
    if os.path.exists(os.path.join(d, '_bekleyenler.csv')):
        B = {r[1] for r in csv.reader(io.open(os.path.join(d, '_bekleyenler.csv'), encoding='utf-8-sig')) if len(r) > 1}
    ekle = lambda r, t, a='': sorun.append([kl, r.get('Urun kimligi', ''), r.get('Dosya', ''), t, a])
    if kl not in MARKA:
        sorun.append([kl, '', '', 'KLASOR_MARKA_YOK', ''])
    sayi = collections.Counter(r['Urun kimligi'] for r in L)
    dosya = collections.defaultdict(set)
    for r in L:
        k = r['Urun kimligi']
        dosya[r['Dosya']].add(k)
        if k not in U:
            ekle(r, 'KAYIT_YOK')
            continue
        if sad(U[k]['marka']) != kl:
            ekle(r, 'MARKA_FARKLI', U[k]['marka'])
        if r['Uygulamadaki ad'].strip() != U[k]['urun_adi'].strip():
            ekle(r, 'AD_FARKLI', U[k]['urun_adi'])
        if sayi[k] > 1:
            ekle(r, 'IKI_KEZ')
        if k in B:
            ekle(r, 'HEM_BEKLEYEN')
        f = os.path.join(d, r['Dosya'])
        if not os.path.exists(f):
            ekle(r, 'DOSYA_YOK')
            continue
        im = Image.open(f).convert('RGB')
        w, h = im.size
        if w != h:
            ekle(r, 'KARE_DEGIL', '%dx%d' % (w, h))
        serit = [im.getpixel((x, y)) for x in range(0, w, max(1, w // 60)) for y in (0, 1, h - 2, h - 1)] + \
                [im.getpixel((x, y)) for y in range(0, h, max(1, h // 60)) for x in (0, 1, w - 2, w - 1)]
        if min(min(c) for c in serit) < 245:
            ekle(r, 'ZEMIN', 'kenar en koyu %d' % min(min(c) for c in serit))
        b = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).convert('L').point(lambda v: 255 if v > 12 else 0).getbbox()
        if not b:
            ekle(r, 'BOS')
            continue
        if b[0] <= 2 or b[1] <= 2 or b[2] >= w - 2 or b[3] >= h - 2:
            ekle(r, 'KENAR', str(b))
        if max(b[2] - b[0], b[3] - b[1]) < 400:
            ekle(r, 'KUCUK', '%d px' % max(b[2] - b[0], b[3] - b[1]))
        kart.append((kl, r['Dosya'], f))
    for ad, ks in dosya.items():
        if len(ks) > 1:
            sorun.append([kl, ' '.join(ks), ad, 'AYNI_DOSYA', ''])
    var = {r['Dosya'] for r in L}
    for f in os.listdir(d):
        if f.lower().endswith('.jpg') and f not in var:
            sorun.append([kl, '', f, 'FAZLA_DOSYA', ''])
with io.open('analiz/guncel/_teslim_denetim.csv', 'w', encoding='utf-8-sig', newline='') as fo:
    w = csv.writer(fo)
    w.writerow(['klasor', 'urun_id', 'dosya', 'sorun', 'ayrinti'])
    w.writerows(sorun)
print('fotograf', len(kart), '| sorunlu satir', len(sorun), dict(collections.Counter(s[3] for s in sorun)))
# kontrol sayfalari: her sayfada 48 fotograf, adiyla
fn = ImageFont.truetype('segoeui.ttf', 11)
fb = ImageFont.truetype('segoeuib.ttf', 11)
S, H, SAY = 8, 230, 48
for p in range(0, len(kart), SAY):
    par = kart[p:p + SAY]
    t = Image.new('RGB', (S * H, -(-len(par) // S) * (H + 30)), (150, 150, 150))
    c = ImageDraw.Draw(t)
    for i, (kl, ad, f) in enumerate(par):
        X, Y = (i % S) * H, (i // S) * (H + 30)
        im = Image.open(f).convert('RGB')
        im.thumbnail((H - 6, H - 6))
        t.paste(im, (X + 3, Y + 3))
        c.text((X + 3, Y + H - 2), kl[:30], fill=(120, 0, 0), font=fb)
        c.text((X + 3, Y + H + 11), ad[:-4][:38], fill=(0, 0, 0), font=fn)
    t.save('analiz/guncel/_denetim_sayfa_%d.png' % (p // SAY + 1))
print('sayfa', -(-len(kart) // SAY))
