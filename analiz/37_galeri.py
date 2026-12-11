# -*- coding: utf-8 -*-
"""Magaza galerilerinden en temiz ambalaj fotografini secmek icin kontrol sayfasi.

Her urun icin magazalarin TUM galeri fotograflarini kucuk resim olarak dizer ve
"temizlik" puanina gore siralar. Puan yalniz siralama icindir; secim gozle yapilir.

Temizlik puani (0-100):
  - kenar seridi beyaz mi (ambalaj fotografi beyaz zeminde cekilir)
  - sag ucte renkli reklam bandi var mi (marka gorsellerinde bant sagda)
  - goruntunun ne kadari bos/beyaz (cok bos = urun kucuk)

Girdi CSV: urun_id, ad, klasor1, klasor2, ...   (klasor = "etiket=yol")
    python analiz/37_galeri.py analiz/guncel/garnier_galeri.csv
"""
import sys, os, io, csv, glob
from PIL import Image, ImageDraw, ImageFont

KUCUK, ETIKET = 170, 18
SUTUN = 8
URUN_SAYFA = int(os.environ.get('URUN_SAYFA', 3))


def yazitipi(boy, kalin=False):
    for ad in (('segoeuib.ttf', 'arialbd.ttf') if kalin else ('segoeui.ttf', 'arial.ttf')):
        try:
            return ImageFont.truetype(ad, boy)
        except Exception:
            continue
    return ImageFont.load_default()


def beyaz(p):
    return p[0] > 235 and p[1] > 235 and p[2] > 235


def temizlik(im):
    k = im.convert('RGB').resize((120, 120))
    px = k.load()
    w, h = k.size
    kenar = [px[x, y] for x in range(w) for y in (0, 1, h - 2, h - 1)] + \
            [px[x, y] for y in range(h) for x in (0, 1, w - 2, w - 1)]
    kenar_beyaz = sum(1 for p in kenar if beyaz(p)) / len(kenar)
    sag = [px[x, y] for x in range(int(w * 0.72), w) for y in range(h)]
    sag_renkli = sum(1 for p in sag if max(p) - min(p) > 45) / len(sag)
    tum = [px[x, y] for x in range(w) for y in range(h)]
    bos = sum(1 for p in tum if beyaz(p)) / len(tum)
    puan = 100 * kenar_beyaz - 120 * sag_renkli - (40 * (bos - 0.85) if bos > 0.85 else 0)
    return max(0, min(100, round(puan)))


def main():
    girdi = sys.argv[1]
    kok = os.path.dirname(os.path.abspath(girdi))
    taban = os.path.splitext(os.path.basename(girdi))[0]
    satirlar = list(csv.reader(io.open(girdi, encoding='utf-8-sig')))[1:]
    f_b, f_k, f_n = yazitipi(15, True), yazitipi(11), yazitipi(12, True)

    import json
    try:
        adlar = json.load(open('analiz/foto_adlari.json', encoding='utf-8'))
    except Exception:
        adlar = {}
    bloklar = []
    for s in satirlar:
        pid, ad = s[0], s[1]
        mevcut = None
        if adlar.get(pid) and os.path.exists(os.path.join('fotograflar', adlar[pid])):
            try:
                mevcut = Image.open(os.path.join('fotograflar', adlar[pid]))
                mevcut.load()
            except Exception:
                mevcut = None
        ogeler = []
        for h in s[2:]:
            if '=' not in h:
                continue
            etiket, yol = h.split('=', 1)
            for f in sorted(glob.glob(os.path.join(yol, '*'))):
                if f.endswith('.json'):
                    continue
                try:
                    im = Image.open(f)
                    im.draft('RGB', (KUCUK * 2, KUCUK * 2))   # buyuk JPEG'i kucuk ac (hiz)
                    im.load()
                    if max(im.size) > KUCUK * 3:
                        im = im.copy()
                        im.thumbnail((KUCUK * 3, KUCUK * 3))
                except Exception:
                    continue
                ogeler.append((temizlik(im), etiket, os.path.basename(f), im))
        ogeler.sort(key=lambda o: -o[0])
        if mevcut is not None:
            ogeler.insert(0, (-1, 'ESKI', 'mevcut-fotograf', mevcut))
        bloklar.append((pid, ad, ogeler))

    for p in range(0, len(bloklar), URUN_SAYFA):
        parca = bloklar[p:p + URUN_SAYFA]
        boylar = [36 + max(1, -(-len(o) // SUTUN)) * (KUCUK + ETIKET + 4) for _, _, o in parca]
        tuval = Image.new('RGB', (SUTUN * KUCUK, sum(boylar)), (255, 255, 255))
        ciz = ImageDraw.Draw(tuval)
        y = 0
        for (pid, ad, ogeler), boy in zip(parca, boylar):
            ciz.rectangle([0, y, tuval.width - 1, y + 30], fill=(235, 242, 240))
            ciz.text((8, y + 6), '%s   (%s)' % (ad, pid), fill=(15, 15, 15), font=f_b)
            for i, (puan, etiket, dosya, im) in enumerate(ogeler):
                x = (i % SUTUN) * KUCUK
                yy = y + 36 + (i // SUTUN) * (KUCUK + ETIKET + 4)
                t = im.convert('RGB').copy()
                t.thumbnail((KUCUK - 8, KUCUK - 8))
                tuval.paste(t, (x + (KUCUK - t.width) // 2, yy + (KUCUK - t.height) // 2))
                ciz.rectangle([x + 1, yy, x + KUCUK - 2, yy + KUCUK + ETIKET], outline=(215, 215, 215))
                ciz.text((x + 4, yy + KUCUK + 1), '%s %s  [%d]' % (etiket, dosya[:13], puan),
                         fill=(20, 60, 140) if puan >= 80 else (120, 120, 120), font=f_k)
            y += boy
        cikti = os.path.join(kok, '%s_%d.png' % (taban, p // URUN_SAYFA + 1))
        tuval.save(cikti)
        print('->', cikti)


if __name__ == '__main__':
    main()
