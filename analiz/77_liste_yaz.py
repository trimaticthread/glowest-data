# -*- coding: utf-8 -*-
"""Elle derlenen kisa marka spesifikasyonundan 74_yeni_teslim.py'nin okudugu <Marka>_liste.csv'yi yazar.

    python analiz/77_liste_yaz.py analiz/guncel/yeni_marka/<marka>/spec.py
spec.py icinde:
    MARKA = 'Neutrogena'
    MAGAZA = 'Gratis, Rossmann, Watsons'          # varsayilan satis yerleri
    U = [  # (ad, tur, durum, foto, not)   foto: 'a028' (76'nin aday no'su) | 'ty:dosya' | yerel yol | ''
        ('Neutrogena Hydro Boost Jel Temizleyici', 'Temizleyici', 'teslim', 'a028', ''), ...]
Aday no'sundan magaza, raftaki ad ve urun sayfasi _aday.json'dan doldurulur.
"""
import sys, io, csv, json, os, runpy

sp = runpy.run_path(sys.argv[1])
kok = os.path.dirname(sys.argv[1])
A = json.load(open(os.path.join(kok, '_aday.json'), encoding='utf-8')) if os.path.exists(os.path.join(kok, '_aday.json')) else {}
rows = []
for i, u in enumerate(sp['U'], 1):
    ad, tur, durum, foto, nt = u[:5]
    ek = u[5] if len(u) > 5 else {}
    raf, kaynak, sayfa, f = ek.get('raf', ad), ek.get('kaynak', ''), ek.get('sayfa', ''), ''
    if foto.startswith('a') and foto[1:].isdigit():
        x = A[foto[1:]]
        raf, kaynak, sayfa, f = ek.get('raf', x['ad']), ek.get('kaynak', x['magaza']), ek.get('sayfa', x['sayfa']), x['foto']
    elif foto:
        f = foto if os.path.exists(foto) else os.path.join(kok, foto)
    rows.append(['%02d' % i, ad, tur, raf, kaynak, f, ek.get('kirp', ''), sayfa, ek.get('magaza', sp['MAGAZA']), durum, nt])
yol = 'analiz/guncel/yeni_marka/%s_liste.csv' % sp['MARKA']
with io.open(yol, 'w', encoding='utf-8-sig', newline='') as fo:
    w = csv.writer(fo)
    w.writerow(['no', 'ad', 'tur', 'raftaki_ad', 'kaynak', 'foto', 'kirp', 'urun_sayfasi', 'magazalar', 'durum', 'not'])
    w.writerows(rows)
import collections
print(sp['MARKA'], len(rows), dict(collections.Counter(r[9] for r in rows)), '->', yol)
