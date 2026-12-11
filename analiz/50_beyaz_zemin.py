# -*- coding: utf-8 -*-
"""Duz/acik zeminli urun fotografinin zeminini SAF BEYAZA cevirir.

Yontem: goruntunun kenarlarindan baslayan bolge buyutme. Bir piksel, komsusu zemine
aitse ve rengi o komsuya cok yakinsa (yumusak gecisleri / gradyani izler) zemine eklenir.
Urunun kenarlari keskin oldugu icin bolge urunun icine girmez. Zemin maskesi hafifce
yumusatilir ve yalniz zemin pikselleri beyaza karistirilir; urun pikselleri degismez.

    python analiz/50_beyaz_zemin.py <girdi> <cikti> [esik]
Modul olarak: beyazlat(PIL.Image) -> PIL.Image
"""
import sys
from collections import deque
from PIL import Image, ImageFilter, ImageChops


def beyazlat(im, esik=7, olcek=500):
    im = im.convert('RGB')
    w, h = im.size
    o = min(1.0, olcek / max(w, h))
    k = im.resize((max(1, int(w * o)), max(1, int(h * o))), Image.BILINEAR) if o < 1 else im
    kw, kh = k.size
    px = k.load()
    zem = bytearray(kw * kh)
    q = deque()
    for x in range(kw):
        for y in (0, kh - 1):
            if not zem[y * kw + x]:
                zem[y * kw + x] = 1
                q.append((x, y))
    for y in range(kh):
        for x in (0, kw - 1):
            if not zem[y * kw + x]:
                zem[y * kw + x] = 1
                q.append((x, y))
    while q:
        x, y = q.popleft()
        p = px[x, y]
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < kw and 0 <= ny < kh and not zem[ny * kw + nx]:
                c = px[nx, ny]
                if abs(c[0] - p[0]) + abs(c[1] - p[1]) + abs(c[2] - p[2]) <= esik:
                    zem[ny * kw + nx] = 1
                    q.append((nx, ny))
    m = Image.frombytes('L', (kw, kh), bytes(255 if v else 0 for v in zem))
    # urun kenarina 1 piksel guvenlik payi: maskeyi daralt, sonra yumusat
    m = m.filter(ImageFilter.MinFilter(3)).resize((w, h), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1.2))
    beyaz = Image.new('RGB', (w, h), (255, 255, 255))
    return Image.composite(beyaz, im, m)


def zemin_beyaz_mi(im):
    k = im.convert('RGB').copy()
    k.thumbnail((300, 300))
    w, h = k.size
    px = k.load()
    kenar = [px[x, y] for x in range(w) for y in (0, h - 1)] + [px[x, y] for y in range(h) for x in (0, w - 1)]
    return min(min(c) for c in kenar) >= 250


if __name__ == '__main__':
    e = int(sys.argv[3]) if len(sys.argv) > 3 else 7
    beyazlat(Image.open(sys.argv[1]), e).save(sys.argv[2], quality=95)
