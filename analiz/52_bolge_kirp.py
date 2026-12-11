# -*- coding: utf-8 -*-
"""Tanitim gorselinden (urun + yazi/rozet/hediye bandi) YALNIZ urunu kirpar.

    python analiz/52_bolge_kirp.py <girdi> <urun_id> [x0 y0 x1 y1] [coklu]
        bolge: 0-1 arasi oran (varsayilan 0 0 0.55 1 = solda duran urun)
        coklu: set gibi birden fazla parcali urunlerde buyuk parcalarin hepsini tutar
        temizle: urunun disinda kalan zemin kirintilarini beyaza karistirir
        haric=x0,y0,x1,y1: urunun DISINDA kalan bir yazi/bant alanini once beyazla orter
        yesil: haric alaninda yalniz yesil baskin pikselleri (logo) siler
        esik=N: zeminden ayirma esigi (varsayilan 16; beyaz urunlerde 4-6)
        -> analiz/guncel/duzeltme/<urun_id>.jpg

Bolge icindeki en buyuk bagli parca urundur; kadraj onun sinirlarina gore alinir.
Istenirse (temizle) urunun disinda kalan, kenardan ulasilan zemin beyaza karistirilir;
urunun ici hic boyanmaz.
"""
import sys, os
from collections import deque
from PIL import Image, ImageFilter, ImageChops
sys.path.insert(0, os.path.dirname(__file__))
k = __import__('49_kutu_ayir')


def etiketle(px, w, h):
    lab, boy = [0] * (w * h), [0]
    for i in range(w * h):
        if px[i] and not lab[i]:
            boy.append(0)
            n = len(boy) - 1
            lab[i] = n
            q = deque([i])
            while q:
                j = q.popleft()
                boy[n] += 1
                x, y = j % w, j // w
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < w and 0 <= ny < h:
                        t = ny * w + nx
                        if px[t] and not lab[t]:
                            lab[t] = n
                            q.append(t)
    return lab, boy


def dolgu(alt, m, r=10):
    """m ile isaretli yazi piksellerini cevredeki zemin/golge rengiyle doldurur (normalize bulaniklik)."""
    ac_ = ImageChops.invert(m)
    pay = ImageChops.multiply(alt, Image.merge('RGB', [ac_] * 3)).filter(ImageFilter.BoxBlur(r))
    ag = ac_.filter(ImageFilter.BoxBlur(r))
    pp, ap = pay.load(), ag.load()
    out = Image.new('RGB', alt.size, 'white')
    op = out.load()
    for y in range(alt.height):
        for x in range(alt.width):
            a = ap[x, y]
            if a > 2:
                op[x, y] = tuple(min(255, int(c * 255 / a)) for c in pp[x, y])
    return out


def kirp(girdi, pid, bolge=(0, 0, 0.55, 1), coklu=False, esik=16, temizle=False, haric=None, yesil=False):
    im = k.ac(girdi)
    W, H = im.size
    if haric:   # urunun olmadigi bir kosedeki yazi/bant (orn. 'Deneme boy hediye'): yalniz koyu/renkli
        # yazi pikselleri beyazla ortulur, urunun acik gri golgesi oldugu gibi kalir
        kut = (int(haric[0] * W), int(haric[1] * H), int(haric[2] * W), int(haric[3] * H))
        alt = im.crop(kut)
        # yazi: cok koyu ya da doygun renkli pikseller (golge acik/orta gri oldugu icin disarida kalir)
        r_, g_, b_ = alt.split()
        doy = ImageChops.subtract(ImageChops.lighter(ImageChops.lighter(r_, g_), b_), ImageChops.darker(ImageChops.darker(r_, g_), b_))
        koyu = ImageChops.lighter(alt.convert('L').point(lambda v: 255 if v < 130 else 0), doy.point(lambda v: 255 if v > 60 else 0))
        if yesil:   # yalniz yesil baskin pikseller (orn. marka kalp logosu); urunun baska renkleri korunur
            koyu = ImageChops.multiply(ImageChops.subtract(g_, r_).point(lambda v: 255 if v > 40 else 0),
                                       ImageChops.subtract(g_, b_).point(lambda v: 255 if v > 40 else 0))
        koyu = koyu.filter(ImageFilter.MaxFilter(5))
        im.paste(dolgu(alt, koyu), kut[:2], koyu)
    reg = im.crop((int(bolge[0] * W), int(bolge[1] * H), int(bolge[2] * W), int(bolge[3] * H)))
    m = k.maske(reg, (255, 255, 255), esik)
    o = 300 / max(reg.size)
    sw, sh = max(1, int(reg.width * o)), max(1, int(reg.height * o))
    ms = m.filter(ImageFilter.MaxFilter(9)).resize((sw, sh), Image.BILINEAR).point(lambda v: 255 if v > 40 else 0)
    lab, boy = etiketle(list(ms.get_flattened_data()), sw, sh)
    enb = max(boy[1:])
    tut = {n for n in range(1, len(boy)) if boy[n] == enb or (coklu and boy[n] >= enb * 0.25)}
    keep = Image.new('L', (sw, sh))
    keep.putdata([255 if l in tut else 0 for l in lab])
    keep = keep.filter(ImageFilter.MaxFilter(5))
    # kenardan ulasilan zemin = urunun disi (urunun icindeki acik renkli alanlar korunur)
    kp = list(keep.get_flattened_data())
    dis = [0] * (sw * sh)
    q = deque(i for i in range(sw * sh) if (i % sw in (0, sw - 1) or i // sw in (0, sh - 1)) and not kp[i])
    for i in q:
        dis[i] = 1
    while q:
        j = q.popleft()
        x, y = j % sw, j // sw
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < sw and 0 <= ny < sh:
                t = ny * sw + nx
                if not kp[t] and not dis[t]:
                    dis[t] = 1
                    q.append(t)
    dm = Image.new('L', (sw, sh))
    dm.putdata([255 if v else 0 for v in dis])
    dm = dm.resize(reg.size, Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.5))
    temiz = Image.composite(Image.new('RGB', reg.size, 'white'), reg, dm) if temizle else reg
    ic = ImageChops.multiply(m, ImageChops.invert(dm).point(lambda v: 255 if v > 128 else 0))
    x0, y0, x1, y1 = ic.getbbox()
    p = temiz.crop((x0, y0, x1, y1))
    pay = int(max(p.size) * 0.08)
    s = max(p.size) + 2 * pay
    t = Image.new('RGB', (s, s), 'white')
    t.paste(p, ((s - p.width) // 2, (s - p.height) // 2))
    os.makedirs('analiz/guncel/duzeltme', exist_ok=True)
    yol = 'analiz/guncel/duzeltme/%s.jpg' % pid
    t.save(yol, quality=95)
    print(yol, t.size, 'parca', len(tut))


if __name__ == '__main__':
    a = sys.argv[1:]
    coklu, temizle, yesil = 'coklu' in a, 'temizle' in a, 'yesil' in a
    har = [tuple(map(float, x[6:].split(','))) for x in a if x.startswith('haric=')]
    es = [int(x[5:]) for x in a if x.startswith('esik=')]
    a = [x for x in a if x not in ('coklu', 'temizle', 'yesil') and not x.startswith(('haric=', 'esik='))]
    kirp(a[0], a[1], tuple(map(float, a[2:6])) if len(a) >= 6 else (0, 0, 0.55, 1), coklu,
         esik=es[0] if es else 16, temizle=temizle, haric=har[0] if har else None, yesil=yesil)
