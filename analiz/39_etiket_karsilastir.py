# -*- coding: utf-8 -*-
"""Secilen fotograf ile magazadaki GUNCEL urun fotografinin etiketlerini yan yana koyar.

Temiz gorunen bir ambalaj fotografi eski etiketli olabilir; bu sayfa ikisinin ayni
etiket oldugunu gozle dogrulamak icindir.

Girdi CSV: ad, secilen, guncel_referans   (adres ya da yerel dosya)
    python analiz/39_etiket_karsilastir.py analiz/guncel/Garnier_etiket_kontrol.csv
"""
import sys, os, io, csv, urllib.request
from PIL import Image, ImageDraw, ImageFont

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'}
EN = 420


def ac(k):
    if k.startswith('http'):
        return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(k, headers=UA), timeout=40).read()))
    return Image.open(k)


def duz(im):
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        z = Image.new('RGB', im.size, 'white')
        z.paste(im, mask=im.split()[-1])
        return z
    return im.convert('RGB')


def urun_kirp(im):
    """Beyaz kenarlari atip urunu buyutur (etiket okunsun diye)."""
    g = im.convert('L').point(lambda v: 255 if v < 238 else 0)
    kutu = g.getbbox()
    return im.crop(kutu) if kutu else im


def main():
    girdi = sys.argv[1]
    satirlar = list(csv.DictReader(io.open(girdi, encoding='utf-8-sig')))
    try:
        f = ImageFont.truetype('segoeuib.ttf', 16)
        f2 = ImageFont.truetype('segoeui.ttf', 13)
    except Exception:
        f = f2 = ImageFont.load_default()
    parcalar = []
    for s in satirlar:
        ikili = []
        for k in ('secilen', 'guncel_referans'):
            try:
                im = urun_kirp(duz(ac(s[k].strip())))
                im = im.resize((EN, int(EN * im.height / im.width))) if im.width > im.height else \
                     im.resize((int(560 * im.width / im.height), 560))
            except Exception as e:
                im = Image.new('RGB', (EN, 200), (250, 230, 230))
                ImageDraw.Draw(im).text((10, 90), 'acilmadi: %s' % e, fill=(150, 0, 0), font=f2)
            ikili.append(im)
        parcalar.append((s['ad'], ikili))
    boy = sum(30 + max(i.height for i in ik) + 10 for _, ik in parcalar)
    t = Image.new('RGB', (2 * EN + 260, boy), 'white')
    c = ImageDraw.Draw(t)
    y = 0
    for ad, (a, b) in parcalar:
        c.rectangle([0, y, t.width, y + 26], fill=(235, 242, 240))
        c.text((8, y + 4), ad + '    [sol: SECILEN  |  sag: MAGAZADAKI GUNCEL]', fill=(10, 10, 10), font=f)
        t.paste(a, (10, y + 30))
        t.paste(b, (EN + 120, y + 30))
        y += 30 + max(a.height, b.height) + 10
    cikti = os.path.splitext(girdi)[0] + '.png'
    t.save(cikti)
    print('->', cikti)


if __name__ == '__main__':
    main()
