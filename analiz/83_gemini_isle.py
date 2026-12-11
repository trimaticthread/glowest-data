# -*- coding: utf-8 -*-
"""Gemini'nin (gemini.google.com, Brave) e-ticaret formatına çevirdiği ürün görsellerini teslime hazırlar (26.10.2026).

Gemini'ye kaynak fotoğraf + "yalnız ürün, saf beyaz zemin, etiket harfi harfine korunsun" istemi verildi; çıktı ekrandan
yakalandı (774 px, köşeleri yuvarlak çerçeveli). Etiketi bozulanlar (Cla06, Niv18) etiket metni satır satır verilerek yeniden
üretildi. Hepsi orijinalle yan yana elle kontrol edildi (analiz/guncel/gemini_test/karsilastirma_gemini.jpg).

    python analiz/83_gemini_isle.py [--yeniden]     # varsayılan: çıktısı olanları atlar
Adımlar: çerçeve kırpılır -> kenara bağlı açık zemin saf beyaza çekilir -> ürün sınırına 30 px payla kırpılır ->
uzun kenar 700 px altındaysa Real-ESRGAN ile 2x büyütülür (80_rembg_isle.buyut2). Çıktı: analiz/guncel/gemini/<anahtar>.png
Ekran yakalamaları analiz/guncel/gemini/kaynak/ altında kalıcı tutulur.
"""
import os, sys, glob, shutil, importlib.util
import numpy as np
from PIL import Image
from scipy import ndimage

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIK = os.path.join(KOK, 'analiz', 'guncel', 'gemini')
TR = os.path.expanduser('~/.claude/projects/C--Users-Trimatic-Desktop-glowestguide/4369bcfb-8578-4855-8679-f56257068ab3/tool-results')
# anahtar -> ekran yakalaması (tool-results'taki ad parçası)
G = {
 'Cla06': '1793021532582-6rj2cd',   # 2. deneme: etiket metni satır satır verildi
 'Cla08': '1793021105172-3edafi',
 'Cre07': '1793021105173-pbyhkx',
 'Niv32': '1793021120186-1ff5bt',
 'Niv34': '1793021120186-ndbhvn',
 'Niv36': '1793021120186-llwpn7',
 'Niv37': '1793021120187-fpwul7',
 'Niv18': '1793021607268-18stn5',   # 2. deneme: "HYALURONİK" düzeltildi
 'Sin20': '1793021131351-3sgs21',
 'The09': '1793021131352-pklp21',
}
sp = importlib.util.spec_from_file_location('r80', os.path.join(KOK, 'analiz', '80_rembg_isle.py'))
r80 = importlib.util.module_from_spec(sp); sp.loader.exec_module(r80)

os.makedirs(os.path.join(CIK, 'kaynak'), exist_ok=True)
for k, parca in G.items():
    if os.path.exists(os.path.join(CIK, k + '.png')) and '--yeniden' not in sys.argv:
        continue
    ky = os.path.join(CIK, 'kaynak', k + '.png')
    if not os.path.exists(ky):
        shutil.copyfile(glob.glob(os.path.join(TR, '*' + parca + '.png'))[0], ky)
    im = Image.open(ky).convert('RGB')
    im = im.crop((32, 32, im.width - 32, im.height - 32))           # Gemini'nin yuvarlak köşeli çerçevesi
    a = np.asarray(im).copy()
    acik = a.min(axis=2) > 250                  # Gemini zemini ~254; daha gevşek eşik beyaz kapakları da siliyor
    lab, _ = ndimage.label(acik)
    kenar = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    zemin = np.isin(lab, kenar[kenar > 0])
    a[zemin] = 255
    urun = ~zemin & (a.min(axis=2) < 250)
    ys, xs = np.where(ndimage.binary_opening(urun, iterations=2))
    p = 30
    r = Image.fromarray(a).crop((max(0, xs.min() - p), max(0, ys.min() - p), min(a.shape[1], xs.max() + p), min(a.shape[0], ys.max() + p)))
    if max(r.size) < 700 and '--hizli' not in sys.argv:   # Gemini çıktısı zaten temiz; büyütme yalnız küçüklerde (CPU'da görsel başı ~6 dk)
        r = r80.buyut2(r)
    r.save(os.path.join(CIK, k + '.png'))
    print(k, r.size, flush=True)
