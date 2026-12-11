# -*- coding: utf-8 -*-
"""Gemini çıktısı + orijinal fotoğraf birleştirme (27.10.2026).

Gemini zemini/kutuyu/lekeyi iyi temizliyor ama küçük etiket yazılarını bazen bozuyor. Ürünün yeri ve şekli çoğunlukla
korunduğu için: orijinal fotoğraf Gemini çıktısına hizalanır (ORB + RANSAC benzerlik dönüşümü), ürün silüeti Gemini
çıktısından alınır (kenara bağlı beyaz zemin dışı), silüetin içi ORİJİNAL piksellerle doldurulur. Sonuç: Gemini'nin
temiz beyaz zemini + orijinal, birebir etiket. Hizalama tutmazsa (iç kısımda fark büyük) None döner.

    from analiz/89_hibrit import birlestir;  birlestir(orijinal_yol, gemini_yol) -> (PIL.Image | None, hata ölçüsü)
    python analiz/89_hibrit.py <orijinal> <gemini> <çıktı>
"""
import sys
import numpy as np
import cv2
from PIL import Image
from scipy import ndimage


def _gri(a):
    return cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)


def birlestir(orj_yol, gem_yol, esik=14.0):
    o = np.asarray(Image.open(orj_yol).convert('RGB'))
    g = np.asarray(Image.open(gem_yol).convert('RGB'))
    orb = cv2.ORB_create(6000)
    k1, d1 = orb.detectAndCompute(_gri(o), None)
    k2, d2 = orb.detectAndCompute(_gri(g), None)
    if d1 is None or d2 is None:
        return None, 999
    m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2)
    if len(m) < 25:
        return None, 999
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    M, ic = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=3.0, maxIters=5000)
    if M is None or ic.sum() < 20:
        return None, 999
    w = cv2.warpAffine(o, M, (g.shape[1], g.shape[0]), flags=cv2.INTER_LANCZOS4, borderValue=(255, 255, 255))
    # ürün silüeti: Gemini çıktısında kenara bağlı saf beyaz dışında kalan
    acik = g.min(axis=2) > 248
    lab, _ = ndimage.label(acik)
    kenar = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    zemin = np.isin(lab, kenar[kenar > 0])
    sil = ndimage.binary_fill_holes(~zemin)
    ic_ = ndimage.binary_erosion(sil, iterations=3)
    # hizalama kontrolü: iç kısımda bulanık fark (yazı farkı değil, şekil/renk farkı ölçülür)
    bo = cv2.GaussianBlur(w, (0, 0), 4).astype(np.float32); bg = cv2.GaussianBlur(g, (0, 0), 4).astype(np.float32)
    hata = float(np.abs(bo - bg)[ic_].mean()) if ic_.any() else 999
    if hata > esik:
        return None, hata
    out = g.copy()
    out[ic_] = w[ic_]
    # kenarda yumuşak geçiş
    yum = cv2.GaussianBlur(ic_.astype(np.float32), (0, 0), 1.2)[..., None]
    out = (w * yum + g * (1 - yum)).astype(np.uint8)
    out[zemin] = 255
    return Image.fromarray(out), hata


if __name__ == '__main__':
    im, h = birlestir(sys.argv[1], sys.argv[2])
    print('hata %.1f' % h, 'tamam' if im else 'TUTMADI')
    if im:
        im.save(sys.argv[3], quality=95)
