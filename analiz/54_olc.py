# -*- coding: utf-8 -*-
"""53_desen_galeri.py klasorundeki fotograflarda beyaz zeminli olanlarin urun yuksekligini olcer.
    python analiz/54_olc.py <klasor> [id6 ...]   -> her kayit icin (ilan_foto, urun yuksekligi, genislik) en buyukten
Yalniz kose pikselleri beyaz (>=245) olan fotograflar sayilir (temiz ambalaj fotografi adayi)."""
import sys, os, glob
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
k = __import__('49_kutu_ayir')
kl = sys.argv[1]
ids = sys.argv[2:] or sorted(os.path.basename(d) for d in glob.glob(kl + '/*') if os.path.isdir(d))
for i in ids:
    out = []
    for f in glob.glob('%s/%s/*/*' % (kl, i)):
        try:
            im = k.ac(f)
        except Exception:
            continue
        w, h = im.size
        if min(min(im.getpixel(p)) for p in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3))) < 245:
            continue
        b = k.maske(im, (255, 255, 255), 16).getbbox()
        if b:
            out.append((b[3] - b[1], b[2] - b[0], os.path.basename(os.path.dirname(f)).split('_')[0] + '_' + os.path.splitext(os.path.basename(f))[0]))
    out.sort(reverse=True)
    print(i, ' '.join('%s:%dx%d' % (n, ww, hh) for hh, ww, n in out[:6]))
