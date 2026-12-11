# -*- coding: utf-8 -*-
"""Koyu renkli (amber / mor / siyah) urunun arkasindaki acik renkli krem/kopuk lekelerini beyaza cevirir.

    python analiz/56_leke_sil.py <girdi> <urun_id> [esik=170] [acma=0]
        acma: urune yapisik ince leke kirintilarini ayirmak icin tek (orn. 9)
        -> analiz/guncel/duzeltme/<urun_id>.jpg

Urun maskesi: esikten koyu pikseller; bosluklar kapatilir, icerideki delikler (acik renkli
etiket yazilari, parlamalar) doldurulur ve en buyuk parca alinir. Maskenin ICI hic degismez;
yalniz disinda kalan her sey (leke, golge, zemin) beyaz yapilir. Yalniz koyu urunlerde kullanilir:
beyaz urunde urun ile leke ayrilamaz.
"""
import sys, os
from collections import deque
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
k = __import__('49_kutu_ayir')


def urun_maskesi(im, esik, acma=0):
    w, h = im.size
    m = im.convert('L').point(lambda v: 255 if v < esik else 0)
    m = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))   # kucuk bosluklari kapat
    if acma:   # urune yapisik ince leke kirintilarini ayir (acma = once daralt, sonra genislet)
        m = m.filter(ImageFilter.MinFilter(acma)).filter(ImageFilter.MaxFilter(acma))
    px = list(m.get_flattened_data())
    # en buyuk koyu parca
    lab = [0] * (w * h)
    enb, enb_n, n = 0, 0, 0
    for i in range(w * h):
        if px[i] and not lab[i]:
            n += 1
            lab[i] = n
            q, say = deque([i]), 0
            while q:
                j = q.popleft()
                say += 1
                x, y = j % w, j // w
                for t in (j - 1 if x else -1, j + 1 if x < w - 1 else -1, j - w, j + w):
                    if 0 <= t < w * h and px[t] and not lab[t]:
                        lab[t] = n
                        q.append(t)
            if say > enb:
                enb, enb_n = say, n
    ic = [1 if l == enb_n else 0 for l in lab]
    # icerideki delikleri doldur: kenardan ulasilamayan her sey urundur
    dis = [0] * (w * h)
    q = deque(i for i in range(w * h) if (i % w in (0, w - 1) or i // w in (0, h - 1)) and not ic[i])
    for i in q:
        dis[i] = 1
    while q:
        j = q.popleft()
        x = j % w
        for t in (j - 1 if x else -1, j + 1 if x < w - 1 else -1, j - w, j + w):
            if 0 <= t < w * h and not ic[t] and not dis[t]:
                dis[t] = 1
                q.append(t)
    mk = Image.new('L', (w, h))
    mk.putdata([0 if d else 255 for d in dis])
    return mk


def temizle(girdi, pid, esik=170, acma=0):
    im = k.ac(girdi)
    o = 700 / max(im.size)
    kucuk = im.resize((int(im.width * o), int(im.height * o)), Image.BILINEAR) if o < 1 else im
    mk = urun_maskesi(kucuk, esik, acma).resize(im.size, Image.BILINEAR)
    mk = mk.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1))   # 1-2 px guvenlik payi, yumusak kenar
    out = Image.composite(im, Image.new('RGB', im.size, 'white'), mk)
    os.makedirs('analiz/guncel/duzeltme', exist_ok=True)
    yol = 'analiz/guncel/duzeltme/%s.jpg' % pid
    out.save(yol, quality=95)
    print(yol, out.size)


if __name__ == '__main__':
    temizle(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 170,
            int(sys.argv[4]) if len(sys.argv) > 4 else 0)
