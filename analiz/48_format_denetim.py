# -*- coding: utf-8 -*-
"""Teslim edilen fotograflari format kuralina gore denetler.

Kural: yalniz urun (kutu/karton/ikinci boy yok), urun kadrajdan kesilmemis,
yazilar okunacak kadar buyuk.

    python analiz/48_format_denetim.py            -> analiz/guncel/_format_denetim.csv + _format_denetim_N.png

Isaretler:
  KESIK   urun goruntunun kenarina degiyor (bir yeri kesilmis olabilir)
  COKLU   bos sutunlarla ayrilan birden fazla buyuk parca var (kutu / ikinci urun)
  KUCUK   urunun yuksekligi 450 px'ten az (yazilar okunmayabilir)
Isaretler yalniz suphe bildirir; karar kontrol sayfasinda gozle verilir.
"""
import os, io, csv, glob
from PIL import Image, ImageDraw, ImageFont

ESIK_BEYAZ = 236


def zemin_rengi(im):
    w, h = im.size
    kose = [im.getpixel(p) for p in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3))]
    return tuple(sorted(c[i] for c in kose)[2] for i in range(3))


def maske(im):
    z = zemin_rengi(im)
    g = im.convert('RGB').point(lambda v: v)
    px = g.load()
    w, h = g.size
    m = Image.new('L', (w, h), 0)
    mp = m.load()
    for y in range(0, h):
        for x in range(0, w):
            p = px[x, y]
            if abs(p[0] - z[0]) + abs(p[1] - z[1]) + abs(p[2] - z[2]) > 36:
                mp[x, y] = 255
    return m


def parcalar(m):
    w, h = m.size
    px = m.load()
    sutun = [sum(1 for y in range(0, h, 3) if px[x, y]) for x in range(w)]
    out, bas = [], None
    for x, n in enumerate(sutun + [0]):
        if n > 0 and bas is None:
            bas = x
        if n == 0 and bas is not None:
            out.append((bas, x - 1, sum(sutun[bas:x])))
            bas = None
    enb = max([p[2] for p in out] or [1])
    return [p for p in out if p[2] > enb * 0.12 and (p[1] - p[0]) > w * 0.04]


def denetle(yol):
    im = Image.open(yol).convert('RGB')
    im.thumbnail((500, 500))
    oran = Image.open(yol).size[0] / im.size[0]
    m = maske(im)
    b = m.getbbox()
    if not b:
        return ['BOS'], 0
    w, h = im.size
    isaret = []
    if b[0] <= 1 or b[1] <= 1 or b[2] >= w - 1 or b[3] >= h - 1:
        isaret.append('KESIK')
    if len(parcalar(m)) > 1:
        isaret.append('COKLU')
    yuk = int((b[3] - b[1]) * oran)
    if yuk < 450:
        isaret.append('KUCUK')
    return isaret, yuk


def main():
    satir = []
    for yol in sorted(glob.glob('guncel-fotograflar/*/*.jpg')):
        isaret, yuk = denetle(yol)
        satir.append([os.path.basename(os.path.dirname(yol)), os.path.basename(yol), ' '.join(isaret), yuk, yol])
    with io.open('analiz/guncel/_format_denetim.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Marka', 'Dosya', 'Isaret', 'Urun yuksekligi', 'Yol'])
        w.writerows(satir)
    supheli = [s for s in satir if s[2]]
    print('toplam', len(satir), 'supheli', len(supheli))
    from collections import Counter
    print(Counter(i for s in supheli for i in s[2].split()))
    f1 = ImageFont.truetype('segoeuib.ttf', 12)
    SUT, HUC = 8, 200
    for p in range(0, len(supheli), 48):
        par = supheli[p:p + 48]
        t = Image.new('RGB', (SUT * HUC, -(-len(par) // SUT) * (HUC + 34)), 'white')
        d = ImageDraw.Draw(t)
        for i, s in enumerate(par):
            x, y = (i % SUT) * HUC, (i // SUT) * (HUC + 34)
            im = Image.open(s[4]).convert('RGB')
            im.thumbnail((HUC - 6, HUC - 6))
            t.paste(im, (x + 3, y + 3))
            d.rectangle([x + 1, y + 1, x + HUC - 2, y + HUC - 2], outline=(200, 200, 200))
            d.text((x + 3, y + HUC), s[2], fill=(180, 0, 0), font=f1)
            d.text((x + 3, y + HUC + 15), (s[0] + '/' + s[1])[:30], fill=(40, 40, 40), font=f1)
        t.save('analiz/guncel/_format_denetim_%d.png' % (p // 48 + 1))


if __name__ == '__main__':
    main()
