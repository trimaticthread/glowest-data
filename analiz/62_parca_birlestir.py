# -*- coding: utf-8 -*-
"""Tarayicida 2x2 parca halinde (600x750) yakalanan urun gorselini birlestirir, beyaz zemine oturtur, cercevelere.
    python analiz/62_parca_birlestir.py <cikti.png> <sol_ust> <sag_ust> <sol_alt> <sag_alt>
Parcalar tool-results altindaki mcp-Claude_Browser-blob-*.png dosyalaridir (kayipsiz).
"""
import sys, importlib.util
from PIL import Image
s = importlib.util.spec_from_file_location('t', 'analiz/38_teslim.py'); t = importlib.util.module_from_spec(s)
sys_argv = sys.argv; sys.argv = ['x']; s.loader.exec_module(t); sys.argv = sys_argv
P = [Image.open(f).convert('RGB') for f in sys.argv[2:6]]
w, h = P[0].size
im = Image.new('RGB', (2 * w, 2 * h), (255, 255, 255))
for i, p in enumerate(P):
    im.paste(p, ((i % 2) * w, (i // 2) * h))
x = t.cercevele(im)
x.save(sys.argv[1])
print(sys.argv[1], im.size, '->', x.size)
