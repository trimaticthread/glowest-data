# -*- coding: utf-8 -*-
"""Secilen ilan fotograflarini yan yana gosterir:  python analiz/55_aday_goster.py <klasor> id6:ilan_foto ... -> analiz/guncel/_aday.png"""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
f = ImageFont.truetype('segoeuib.ttf', 14)
kl, L = sys.argv[1], sys.argv[2:]
H, C = 300, 6
t = Image.new('RGB', (C * H, -(-len(L) // C) * (H + 22)), 'white')
d = ImageDraw.Draw(t)
for j, s in enumerate(L):
    i, n = s.split(':')
    il, ft = n.split('_')
    p = glob.glob('%s/%s/%s_*/%s.*' % (kl, i, il, ft))[0]
    im = Image.open(p).convert('RGB'); sz = im.size; im.thumbnail((H - 6, H - 6))
    x, y = (j % C) * H, (j // C) * (H + 22)
    t.paste(im, (x + 3, y + 3)); d.rectangle([x + 1, y + 1, x + H - 2, y + H - 2], outline=(200, 200, 200))
    d.text((x + 4, y + H + 2), '%s %dx%d' % (s, sz[0], sz[1]), fill=(200, 0, 0), font=f)
t.save('analiz/guncel/_aday.png')
