# -*- coding: utf-8 -*-
"""Yan yana duran urun + kutu fotograflarinda istenen parcayi (yalniz urunu) kirpar.

    python analiz/49_kutu_ayir.py goster <liste.csv>        parcalari numarali kontrol sayfasi
    python analiz/49_kutu_ayir.py kes <girdi> <parca no> <urun_id>
        -> analiz/guncel/duzeltme/<urun_id>.jpg

Parca: zemin renginden farkli piksellerin, bos sutunlarla ayrilmis yatay bolumleri
(soldan saga 1, 2, 3...). Hicbir pikseli boyamaz; yalniz kirpar ve zemin renginde pay ekler.
"""
import sys, os, io, csv
from PIL import Image, ImageDraw, ImageFont


def ac(yol):
    im = Image.open(yol)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        z = Image.new('RGBA', im.size, (255, 255, 255, 255))
        z.alpha_composite(im)
        im = z
    return im.convert('RGB')


def zemin(im):
    w, h = im.size
    k = [im.getpixel(p) for p in ((3, 3), (w - 4, 3), (3, h - 4), (w - 4, h - 4))]
    return tuple(sorted(c[i] for c in k)[2] for i in range(3))


def maske(im, z, esik=40):
    r, g, b = [c.point(lambda v, zz=zz: 255 if abs(v - zz) > esik // 2 else 0) for c, zz in zip(im.split(), z)]
    from PIL import ImageChops
    return ImageChops.lighter(ImageChops.lighter(r, g), b)


def parcalar(im):
    z = zemin(im)
    m = maske(im, z)
    w, h = m.size
    px = m.load()
    sutun = [sum(1 for y in range(0, h, 2) if px[x, y]) for x in range(w)]
    out, bas = [], None
    for x, n in enumerate(sutun + [0]):
        if n > 1 and bas is None:
            bas = x
        if n <= 1 and bas is not None:
            if x - bas > w * 0.03:
                kutu = m.crop((bas, 0, x, h)).getbbox()
                out.append((bas, kutu[1], x, kutu[3]))
            bas = None
    return out, z


def kes(girdi, no, pid):
    im = ac(girdi)
    ps, z = parcalar(im)
    x0, y0, x1, y1 = ps[no - 1]
    k = im.crop((x0, y0, x1, y1))
    pay = int(max(k.size) * 0.08)
    s = max(k.size) + 2 * pay
    t = Image.new('RGB', (s, s), z)
    t.paste(k, ((s - k.width) // 2, (s - k.height) // 2))
    os.makedirs('analiz/guncel/duzeltme', exist_ok=True)
    yol = 'analiz/guncel/duzeltme/%s.jpg' % pid
    t.save(yol, quality=95)
    print(yol, t.size)


def goster(liste):
    f = ImageFont.truetype('segoeuib.ttf', 14)
    satir = list(csv.DictReader(io.open(liste, encoding='utf-8-sig')))
    HUC = 300
    t = Image.new('RGB', (4 * HUC, -(-len(satir) // 4) * (HUC + 30)), 'white')
    d = ImageDraw.Draw(t)
    for i, s in enumerate(satir):
        im = ac(s['yol'])
        ps, z = parcalar(im)
        o = (HUC - 10) / max(im.size)
        k = im.resize((int(im.width * o), int(im.height * o)))
        kd = ImageDraw.Draw(k)
        for j, (x0, y0, x1, y1) in enumerate(ps):
            kd.rectangle([x0 * o, y0 * o, x1 * o, y1 * o], outline=(255, 0, 0), width=2)
            kd.text((x0 * o + 3, y0 * o + 2), str(j + 1), fill=(255, 0, 0), font=f)
        x, y = (i % 4) * HUC, (i // 4) * (HUC + 30)
        t.paste(k, (x + 5, y + 5))
        d.text((x + 5, y + HUC - 2), '%d) %s %s' % (i + 1, s['id'][:6], os.path.basename(s['yol'])[:26]), fill=(0, 0, 0), font=f)
    t.save(liste.replace('.csv', '_parcalar.png'))
    print('->', liste.replace('.csv', '_parcalar.png'))


if __name__ == '__main__':
    if sys.argv[1] == 'goster':
        goster(sys.argv[2])
    else:
        kes(sys.argv[2], int(sys.argv[3]), sys.argv[4])
