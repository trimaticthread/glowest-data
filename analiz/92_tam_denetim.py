# -*- coding: utf-8 -*-
"""Teslim setindeki BÜTÜN fotoğrafların tam denetimi (29.10.2026).

    python analiz/92_tam_denetim.py
Yalnız yeni katalogdaki ürünler (GlowGuide_Rapor/6_Cikarilacaklar.csv'dekiler hariç).
Her fotoğraf için: kaynak, boyut, kenar beyazlığı, kesik mi, gölge oranı, Korendy filigranı skoru, Gemini ile mi işlendi,
dosya tarihi (25.10 öncesi = Şeyma'nın onayladığı zip'te vardı).
Çıktı: analiz/guncel/_tam_denetim.csv
"""
import os, io, csv, glob, datetime
import numpy as np
import cv2
from scipy import ndimage

R = 'C:/Users/Trimatic/Desktop/GlowGuide_Rapor'
CIK = {r['kimlik'] for r in csv.DictReader(io.open(R + '/6_Cikarilacaklar.csv', encoding='utf-8-sig'))}
ONAY_SINIR = datetime.datetime(2026, 10, 25).timestamp()

# Korendy filigranı ("korendy" yazısı, yarı saydam beyaz) — yüksek geçiren süzgeçten geçmiş şablon
tpl = cv2.imread('analiz/guncel/_filigran_sablon.png', cv2.IMREAD_GRAYSCALE).astype(np.float32)


def hp(a):
    return a - cv2.GaussianBlur(a, (0, 0), 3)


T = hp(tpl)


def filigran(g):
    a = hp(g.astype(np.float32)); en = 0.0
    for s in (0.6, 0.8, 1.0, 1.25, 1.5, 1.9, 2.4):
        t = cv2.resize(T, None, fx=s, fy=s)
        if t.shape[0] >= a.shape[0] or t.shape[1] >= a.shape[1]:
            continue
        r = cv2.matchTemplate(a, t, cv2.TM_CCOEFF_NORMED)
        en = max(en, float(r.max()))
    return en


satir = []
for lp in sorted(glob.glob('guncel-fotograflar/**/_liste.csv', recursive=True) + glob.glob('yeni-urunler/**/_liste.csv', recursive=True)):
    d = os.path.dirname(lp)
    for r in csv.DictReader(io.open(lp, encoding='utf-8-sig')):
        k = r.get('Urun kimligi') or ''
        if k in CIK:
            continue
        f = os.path.join(d, r['Dosya'])
        if not os.path.exists(f):
            satir.append({'kimlik': k, 'marka': os.path.basename(d), 'dosya': r['Dosya'], 'sorun': 'DOSYA YOK'}); continue
        im = cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_COLOR)
        h, w = im.shape[:2]
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        sat = im.max(2).astype(int) - im.min(2).astype(int)
        b = max(3, w // 100)
        kenar = np.concatenate([g[:b].ravel(), g[-b:].ravel(), g[:, :b].ravel(), g[:, -b:].ravel()])
        kesik = bool((g[:2] < 225).any() or (g[-2:] < 225).any() or (g[:, :2] < 225).any() or (g[:, -2:] < 225).any())
        beyaz = g >= 248
        lab, _ = ndimage.label(beyaz)
        zk = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); zk = zk[zk > 0]
        zemin = np.isin(lab, zk)
        gri = (g >= 200) & (g < 248) & (sat < 14)
        komsu = ndimage.binary_dilation(zemin, iterations=2)
        lab2, n2 = ndimage.label(gri)
        if n2:
            dokun = np.unique(lab2[komsu & gri]); dokun = dokun[dokun > 0]
            golge = np.isin(lab2, dokun)
        else:
            golge = np.zeros_like(gri)
        urun = ~zemin & ~golge
        go = float(golge.sum()) / max(1, urun.sum())
        fs = filigran(g)
        kay = r.get('Fotograf kaynagi') or ''
        satir.append({'kimlik': k, 'grup': 'yeni' if d.startswith('yeni') else 'uygulama', 'marka': os.path.basename(d), 'dosya': r['Dosya'], 'ad': r.get('Uygulamadaki ad', ''),
                      'kaynak': kay, 'gemini': 'evet' if 'Gemini' in kay or 'gemini' in (r.get('Not') or '').lower() else '',
                      'genislik': w, 'yukseklik': h, 'kucuk': 'evet' if min(w, h) < 600 else '',
                      'kenar_min': int(kenar.min()), 'kenar_beyaz_yuzde': round(float((kenar >= 245).mean()) * 100, 1),
                      'kesik': 'evet' if kesik else '', 'golge_orani': round(go, 4), 'filigran_skor': round(fs, 3),
                      'tarih': datetime.datetime.fromtimestamp(os.path.getmtime(f)).strftime('%Y-%m-%d %H:%M'),
                      'onayli_zipte': 'evet' if os.path.getmtime(f) < ONAY_SINIR else ''})
with io.open('analiz/guncel/_tam_denetim.csv', 'w', encoding='utf-8-sig', newline='') as fh:
    al = list(max(satir, key=len).keys())
    wr = csv.DictWriter(fh, fieldnames=al); wr.writeheader(); wr.writerows(satir)
print('denetlenen', len(satir))
