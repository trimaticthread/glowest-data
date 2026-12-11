# -*- coding: utf-8 -*-
"""Indirilmis fotograflari numarali sayfalar halinde birlestirir.

Makine kontrolu adresin acildigini ve gercek gorsel oldugunu dogrular; fotografin
DOGRU URUNE ait olup olmadigini soyleyemez. Bunun icin bakmak gerekir. Bu betik
her sayfada 24 urunu numarali kutulara dizer; numaralar ayni klasordeki
metin dosyasinda urun adiyla eslesir.

    python analiz/12_gozle_bak.py DUSUK        dusuk guvenlileri sayfala
    python analiz/12_gozle_bak.py ORTA 2       ORTA'nin 2. sayfasi
    python analiz/12_gozle_bak.py YUKSEK
"""
import sys, os, json, io
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, 'analiz')
from adlandirma import harita

KLASOR = 'fotograflar'
CIKTI = 'analiz/kontrol'
SUTUN, SATIR = 5, 4
HUCRE, ETIKET = 252, 46


def yazitipi(boy):
    for ad in ('segoeui.ttf', 'arial.ttf', 'DejaVuSans.ttf'):
        try:
            return ImageFont.truetype(ad, boy)
        except Exception:
            continue
    return ImageFont.load_default()


def sayfala(kayitlar, baslik, hedef):
    g = SUTUN * SATIR
    en = SUTUN * HUCRE
    boy = SATIR * (HUCRE + ETIKET) + 34
    tuval = Image.new('RGB', (en, boy), (245, 247, 247))
    ciz = ImageDraw.Draw(tuval)
    ust = yazitipi(15)
    kucuk = yazitipi(12)
    ciz.text((10, 9), baslik, fill=(20, 26, 28), font=ust)

    for i, k in enumerate(kayitlar[:g]):
        sx = (i % SUTUN) * HUCRE
        sy = 34 + (i // SUTUN) * (HUCRE + ETIKET)
        ciz.rectangle([sx + 2, sy + 2, sx + HUCRE - 3, sy + HUCRE + ETIKET - 3],
                      fill=(255, 255, 255), outline=(214, 222, 221))
        yol = os.path.join(KLASOR, ADLAR.get(k['id'], k['id'] + '.webp'))
        if os.path.exists(yol):
            try:
                im = Image.open(yol).convert('RGB')
                im.thumbnail((HUCRE - 22, HUCRE - 22), Image.LANCZOS)
                tuval.paste(im, (sx + (HUCRE - im.width) // 2,
                                 sy + (HUCRE - im.height) // 2))
            except Exception:
                ciz.text((sx + 12, sy + 90), 'acilmadi', fill=(170, 70, 60), font=kucuk)
        ciz.text((sx + 9, sy + HUCRE + 2), '%d' % (i + 1), fill=(13, 122, 104), font=ust)
        ad = k['marka'] + ' ' + k['ad']
        sat, satirlar = '', []
        for kel in ad.split():
            if len(sat) + len(kel) > 34:
                satirlar.append(sat); sat = kel
            else:
                sat = (sat + ' ' + kel).strip()
        satirlar.append(sat)
        for j, l in enumerate(satirlar[:3]):
            ciz.text((sx + 30, sy + HUCRE + 1 + j * 14), l, fill=(60, 74, 77), font=kucuk)
    tuval.save(hedef, 'PNG')
    return hedef


ADLAR = {}


def main():
    os.makedirs(CIKTI, exist_ok=True)
    global ADLAR
    try:
        ADLAR = json.load(open('analiz/foto_adlari.json', encoding='utf-8'))
    except Exception:
        ADLAR = {}
    guven = (sys.argv[1] if len(sys.argv) > 1 else 'DUSUK').upper()
    sayfa = int(sys.argv[2]) if len(sys.argv) > 2 else 0   # 0 = tum sayfalar
    if guven == 'YEDEK':
        sec = json.load(open('analiz/yedek_adaylar.json', encoding='utf-8'))
    else:
        d = json.load(open('analiz/yeni_fotograflar.json', encoding='utf-8'))
        sec = [x for x in d if x['guven'] == guven]
    sec.sort(key=lambda x: (x['marka'], x['ad']))
    g = SUTUN * SATIR
    toplam = (len(sec) + g - 1) // g
    sayfalar = range(1, toplam + 1) if sayfa == 0 else [sayfa]
    for sf in sayfalar:
        dilim = sec[(sf - 1) * g: sf * g]
        if not dilim:
            continue
        ad = '%s-%02d' % (guven.lower(), sf)
        sayfala(dilim, '%s guven - sayfa %d/%d' % (guven, sf, toplam),
                os.path.join(CIKTI, ad + '.png'))
        with io.open(os.path.join(CIKTI, ad + '.txt'), 'w', encoding='utf-8') as f:
            for i, k in enumerate(dilim, 1):
                f.write('%2d|%s|%s|%s|%s|%s\n' % (
                    i, k['id'], k['marka'], k['ad'], k['kaynak_tam_ad'][:90], k['foto']))
    print('%s: %d urun, %d sayfa -> %s/' % (guven, len(sec), toplam, CIKTI))


if __name__ == '__main__':
    main()
