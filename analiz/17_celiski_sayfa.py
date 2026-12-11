# -*- coding: utf-8 -*-
"""Celiskili eslesmeler icin yan yana karsilastirma sayfasi.

Solda BIZIM sectigimiz fotograf, saginda ayni urunu tasiyan BASKA magazanin
fotografi. Ikisi tutmuyorsa hangisinin dogru oldugu gozle karar verilir.

    python analiz/17_celiski_sayfa.py            CELISKI olanlar
    python analiz/17_celiski_sayfa.py BENZER     BENZER olanlar
"""
import sys, os, io, json, urllib.request
import concurrent.futures as cf
from PIL import Image, ImageDraw, ImageFont

KLASOR = 'fotograflar'
CIKTI = 'analiz/kontrol'
ONBELLEK = 'analiz/karsi_gorsel'
SATIR = 5                    # sayfada kac urun
HUCRE, ETIKET = 250, 58
UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36')}


def yazitipi(b):
    for ad in ('segoeui.ttf', 'arial.ttf', 'DejaVuSans.ttf'):
        try:
            return ImageFont.truetype(ad, b)
        except Exception:
            pass
    return ImageFont.load_default()


def indir_karsi(is_):
    pid, url = is_
    yol = os.path.join(ONBELLEK, pid + '.webp')
    if os.path.exists(yol):
        return
    try:
        r = urllib.request.Request(url, headers=UA)
        ham = urllib.request.urlopen(r, timeout=25).read(4000000)
        im = Image.open(io.BytesIO(ham))
        im.load()
        im = im.convert('RGB')
        im.thumbnail((500, 500), Image.LANCZOS)
        im.save(yol, 'WEBP', quality=80)
    except Exception:
        pass


def koy(tuval, yol, x, y, kutu):
    if not yol or not os.path.exists(yol):
        return False
    try:
        im = Image.open(yol).convert('RGB')
        im.thumbnail((kutu, kutu), Image.LANCZOS)
        tuval.paste(im, (x + (kutu - im.width) // 2, y + (kutu - im.height) // 2))
        return True
    except Exception:
        return False


def sayfala(kayitlar, baslik, hedef):
    en = 2 * HUCRE + 30
    boy = len(kayitlar) * (HUCRE + ETIKET) + 40
    t = Image.new('RGB', (en, boy), (245, 247, 247))
    c = ImageDraw.Draw(t)
    b1, b2, b3 = yazitipi(15), yazitipi(12), yazitipi(11)
    c.text((12, 10), baslik, fill=(20, 26, 28), font=b1)
    c.text((HUCRE // 2 - 20, 27), 'BIZIMKI', fill=(13, 122, 104), font=b3)
    c.text((HUCRE + 30 + HUCRE // 2 - 40, 27), 'BASKA MAGAZA', fill=(168, 68, 58), font=b3)

    for i, k in enumerate(kayitlar):
        y = 42 + i * (HUCRE + ETIKET)
        for sx in (0, HUCRE + 30):
            c.rectangle([sx + 2, y, sx + HUCRE - 2, y + HUCRE], fill=(255, 255, 255),
                        outline=(214, 222, 221))
        koy(t, os.path.join(KLASOR, k['id'] + '.webp'), 0, y, HUCRE - 16)
        var = koy(t, os.path.join(ONBELLEK, k['id'] + '.webp'), HUCRE + 30, y, HUCRE - 16)
        if not var:
            c.text((HUCRE + 30 + 60, y + HUCRE // 2), 'indirilemedi', fill=(150, 150, 150), font=b2)
        c.text((6, y + HUCRE + 3), '%d' % (i + 1), fill=(13, 122, 104), font=b1)
        c.text((30, y + HUCRE + 4), (k['marka'] + ' ' + k['ad'])[:64], fill=(50, 62, 65), font=b2)
        c.text((30, y + HUCRE + 20), 'bizim kaynak: %s' % k['kaynak'], fill=(110, 125, 128), font=b3)
        c.text((30, y + HUCRE + 34), 'karsi: %s  |  %s' % (k['magaza'], k['karsi_ad'][:52]),
               fill=(150, 80, 70), font=b3)
    t.save(hedef, 'PNG')


def main():
    hedef_sonuc = (sys.argv[1] if len(sys.argv) > 1 else 'CELISKI').upper()
    os.makedirs(CIKTI, exist_ok=True)
    os.makedirs(ONBELLEK, exist_ok=True)
    cap = json.load(open('analiz/kaynak_capraz.json', encoding='utf-8'))
    adaylar = {x['id']: x for x in json.load(open('analiz/yeni_fotograflar.json', encoding='utf-8'))}

    sec = []
    for pid, r in cap.items():
        if r.get('sonuc') != hedef_sonuc or pid not in adaylar:
            continue
        k = r.get('karsilastirilan') or []
        if not k:
            continue
        en = max(k, key=lambda z: z['fark'])          # en cok ayrisan
        x = adaylar[pid]
        sec.append({'id': pid, 'marka': x['marka'], 'ad': x['ad'], 'kaynak': x['kaynak'],
                    'magaza': en['magaza'], 'karsi_ad': en['ad'],
                    'karsi_gorsel': en['gorsel'], 'fark': en['fark']})
    sec.sort(key=lambda z: (-z['fark'], z['marka']))
    print('%s: %d urun' % (hedef_sonuc, len(sec)))
    if not sec:
        return

    with cf.ThreadPoolExecutor(10) as ex:
        list(ex.map(indir_karsi, [(s['id'], s['karsi_gorsel']) for s in sec]))

    toplam = (len(sec) + SATIR - 1) // SATIR
    for i in range(toplam):
        dilim = sec[i * SATIR:(i + 1) * SATIR]
        ad = '%s-%02d' % (hedef_sonuc.lower(), i + 1)
        sayfala(dilim, '%s - sayfa %d/%d' % (hedef_sonuc, i + 1, toplam),
                os.path.join(CIKTI, ad + '.png'))
        with io.open(os.path.join(CIKTI, ad + '.txt'), 'w', encoding='utf-8') as f:
            for j, k in enumerate(dilim, 1):
                f.write('%d|%s|%s|%s|fark:%d|%s\n' % (j, k['id'], k['marka'], k['ad'],
                                                      k['fark'], k['magaza']))
    print('-> %d sayfa  %s/%s-*.png' % (toplam, CIKTI, hedef_sonuc.lower()))


if __name__ == '__main__':
    main()
