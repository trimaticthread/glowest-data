# -*- coding: utf-8 -*-
"""Beyaz zeminde yan yana duran birden fazla urunden EN BUYUGUNU kirpar.
Hicbir pikseli boyamaz/degistirmez; yalnizca kirpar ve kenara beyaz pay ekler.

    python analiz/47_tek_urun_kirp.py <girdi> <cikti>
"""
import sys
from PIL import Image


def kirp(girdi, cikti):
    im = Image.open(girdi)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        z = Image.new('RGBA', im.size, (255, 255, 255, 255))
        z.alpha_composite(im)
        im = z
    im = im.convert('RGB')
    w, h = im.size
    gri = im.convert('L').point(lambda p: 255 if p < 238 else 0)
    px = gri.load()
    sutun = [sum(1 for y in range(0, h, 2) if px[x, y]) for x in range(w)]
    # bos sutunlarla ayrilan parcalar
    parca, bas = [], None
    for x, n in enumerate(sutun + [0]):
        if n > 0 and bas is None:
            bas = x
        if n == 0 and bas is not None:
            parca.append((bas, x - 1, sum(sutun[bas:x])))
            bas = None
    # cok kucuk kirintilari (golge, nokta) at
    parca = [p for p in parca if p[2] > max(sutun) * 3]
    if len(parca) < 2:
        raise SystemExit('tek parca bulundu, kirpmaya gerek yok: ' + girdi)
    x0, x1, _ = max(parca, key=lambda p: p[2])
    kutu = gri.crop((x0, 0, x1 + 1, h)).getbbox()
    y0, y1 = kutu[1], kutu[3]
    k = im.crop((x0, y0, x1 + 1, y1))
    pay = int(max(k.size) * 0.08)
    kenar = max(k.size) + 2 * pay
    t = Image.new('RGB', (kenar, kenar), (255, 255, 255))
    t.paste(k, ((kenar - k.width) // 2, (kenar - k.height) // 2))
    t.save(cikti, quality=95)
    print(cikti, 'parca', len(parca), 'boyut', t.size)


if __name__ == '__main__':
    kirp(sys.argv[1], sys.argv[2])
