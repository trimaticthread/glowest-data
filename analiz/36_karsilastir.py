# -*- coding: utf-8 -*-
"""Guncel ambalaj kontrol sayfasi: her urun icin MEVCUT fotograf ile magaza
adaylarini ayni satira dizer. Gozle karsilastirma icindir; hicbir seyi
uygulamaz.

Girdi CSV (UTF-8) sutunlari:
    urun_id, ad, aday1, aday2, ...
    aday hucresi "etiket=adres" ya da "etiket=yerel/dosya.jpg" (bos olabilir)

    python analiz/36_karsilastir.py analiz/guncel/garnier_tr.csv

Cikti: girdiyle ayni klasorde <ad>_sayfa_N.png (sayfa basina 8 urun) ve
indirilen adaylar <klasor>/gorsel/ icinde.
"""
import sys, os, io, csv, json, hashlib, urllib.request
from PIL import Image, ImageDraw, ImageFont

HUCRE, ETIKET, SOL = 300, 26, 260
SATIR_BOY = HUCRE + ETIKET + 8
SAYFA = 8
UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/130.0 Safari/537.36'),
      'Accept': 'image/avif,image/webp,image/*,*/*;q=0.8'}


def yazitipi(boy, kalin=False):
    for ad in (('segoeuib.ttf', 'arialbd.ttf') if kalin else ('segoeui.ttf', 'arial.ttf')):
        try:
            return ImageFont.truetype(ad, boy)
        except Exception:
            continue
    return ImageFont.load_default()


def getir(adres, klasor):
    """Uzak adresi bir kez indirir (onbellek), yerel yolu dondurur."""
    if not adres:
        return None
    if not adres.startswith('http'):
        return adres if os.path.exists(adres) else None
    ad = hashlib.md5(adres.encode()).hexdigest()[:16] + '.img'
    yol = os.path.join(klasor, ad)
    if not os.path.exists(yol):
        try:
            r = urllib.request.urlopen(urllib.request.Request(adres, headers=UA), timeout=30)
            open(yol, 'wb').write(r.read())
        except Exception as e:
            print('  ! indirilemedi:', adres[:90], e)
            return None
    return yol


def satir_kir(ciz, metin, font, en):
    kel, sat, out = metin.split(), '', []
    for k in kel:
        d = (sat + ' ' + k).strip()
        if ciz.textlength(d, font=font) > en and sat:
            out.append(sat)
            sat = k
        else:
            sat = d
    if sat:
        out.append(sat)
    return out


def main():
    girdi = sys.argv[1]
    kok = os.path.dirname(os.path.abspath(girdi))
    taban = os.path.splitext(os.path.basename(girdi))[0]
    gorsel = os.path.join(kok, 'gorsel')
    os.makedirs(gorsel, exist_ok=True)
    adlar = json.load(open('analiz/foto_adlari.json', encoding='utf-8'))

    satirlar = list(csv.reader(io.open(girdi, encoding='utf-8-sig')))
    bas, satirlar = satirlar[0], satirlar[1:]
    sutun = max(len(s) for s in satirlar) - 2 + 1          # +1: mevcut fotograf
    f_ad, f_kucuk, f_no = yazitipi(15, True), yazitipi(13), yazitipi(13, True)

    for p in range(0, len(satirlar), SAYFA):
        parca = satirlar[p:p + SAYFA]
        en = SOL + sutun * HUCRE
        tuval = Image.new('RGB', (en, len(parca) * SATIR_BOY), (255, 255, 255))
        ciz = ImageDraw.Draw(tuval)
        for i, s in enumerate(parca):
            y = i * SATIR_BOY
            no, pid, ad = p + i + 1, s[0], s[1]
            ciz.rectangle([0, y, en - 1, y + SATIR_BOY - 2], outline=(210, 210, 210))
            ciz.text((8, y + 8), '%d' % no, fill=(13, 122, 104), font=f_no)
            for j, l in enumerate(satir_kir(ciz, ad, f_ad, SOL - 40)[:9]):
                ciz.text((34, y + 8 + j * 19), l, fill=(20, 20, 20), font=f_ad)
            ciz.text((34, y + SATIR_BOY - 26), pid, fill=(120, 120, 120), font=f_kucuk)
            hucreler = [('MEVCUT', os.path.join('fotograflar', adlar.get(pid, '')) if adlar.get(pid) else '')]
            for h in s[2:]:
                if '=' in h:
                    e, a = h.split('=', 1)
                    hucreler.append((e, a))
                elif h:
                    hucreler.append(('?', h))
            for k, (etiket, adres) in enumerate(hucreler):
                x = SOL + k * HUCRE
                yol = getir(adres, gorsel)
                ciz.text((x + 8, y + 4), etiket, fill=(150, 30, 30) if k == 0 else (20, 60, 140), font=f_no)
                if yol:
                    try:
                        im = Image.open(yol).convert('RGB')
                        im.thumbnail((HUCRE - 16, HUCRE - 16))
                        tuval.paste(im, (x + (HUCRE - im.width) // 2, y + ETIKET + (HUCRE - im.height) // 2))
                    except Exception:
                        ciz.text((x + 20, y + 120), 'acilmadi', fill=(170, 60, 60), font=f_kucuk)
                elif adres:
                    ciz.text((x + 20, y + 120), 'indirilemedi', fill=(170, 60, 60), font=f_kucuk)
        cikti = os.path.join(kok, '%s_sayfa_%d.png' % (taban, p // SAYFA + 1))
        tuval.save(cikti)
        print('->', cikti)


if __name__ == '__main__':
    main()
