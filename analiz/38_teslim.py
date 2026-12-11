# -*- coding: utf-8 -*-
"""Secilen guncel fotograflari marka klasorlerine, URUN ADIYLA kaydeder.

    python analiz/38_teslim.py analiz/guncel/Garnier_secim.csv [cikti kok klasoru, varsayilan guncel-fotograflar]

Girdi CSV sutunlari:
    urun_id, uygulamadaki_ad, raftaki_ad, kaynak, foto, urun_sayfasi, not
    (foto: adres ya da yerel dosya)

Cikti (proje kokunde):
    guncel-fotograflar/<Marka>/<uygulamadaki ad>.jpg
    guncel-fotograflar/<Marka>/_liste.csv          Seyma'nin arayacagi liste
    guncel-fotograflar/<Marka>/_kontrol_sayfasi.png  hepsi bir arada, adlariyla
"""
import sys, os, io, csv, re, urllib.request
from PIL import Image, ImageDraw, ImageFont

UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/130.0 Safari/537.36')}
YASAK = re.compile(r'[\\/:*?"<>|]+')


def dosya_adi(ad):
    ad = YASAK.sub('-', ad).strip(' .')
    return re.sub(r'\s+', ' ', ad)[:150]


def oku(foto):
    if foto.startswith('http'):
        veri = urllib.request.urlopen(urllib.request.Request(foto, headers=UA), timeout=40).read()
        return Image.open(io.BytesIO(veri))
    return Image.open(foto)


def beyaza(im):
    """Seffaf PNG'yi beyaz zemine oturtur, JPEG icin RGB yapar."""
    if im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info):
        im = im.convert('RGBA')
        zemin = Image.new('RGB', im.size, (255, 255, 255))
        zemin.paste(im, mask=im.split()[-1])
        return zemin
    return im.convert('RGB')


def zemini_beyazlat(im):
    """Acik ve notr (gri/krem) zemini SAF BEYAZA ceker: zemin rengini 255'e esleyen tek bir
    seviye (levels) ayari. Urunun sekli/yazisi degismez, yalniz genel parlaklik biraz acilir.
    Renkli zeminlerde urun rengi bozulacagi icin uygulanmaz (None dondurur)."""
    k = im.copy()
    k.thumbnail((300, 300))
    w, h = k.size
    px = k.load()
    kenar = [px[x, y] for x in range(w) for y in (0, 1, h - 2, h - 1)] + [px[x, y] for y in range(h) for x in (0, 1, w - 2, w - 1)]
    if min(min(c) for c in kenar) >= 250:
        return im
    bg = [sorted(c[i] for c in kenar)[int(len(kenar) * 0.35)] for i in range(3)]
    if min(bg) < 205 or max(bg) - min(bg) > 20:
        return None
    lut = []
    for i in range(3):
        g = 255.0 / bg[i]
        lut += [255 if v * g >= 250 else int(v * g + 0.5) for v in range(256)]
    return im.point(lut)


def cercevele(im):
    """Acik zeminli fotografta urunu sinirindan kirpar, ortalar, her yana esit pay birakir.
    Pikselleri degistirmez; zemin renginde kare tuvale yerlestirir."""
    w, h = im.size
    k = [im.getpixel(p) for p in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3))]
    z = tuple(sorted(c[i] for c in k)[2] for i in range(3))
    if min(z) < 225:          # renkli/fotografik zemin: dokunma
        return im
    from PIL import ImageChops
    fark = ImageChops.difference(im, Image.new('RGB', im.size, z)).convert('L').point(lambda v: 255 if v > 24 else 0)
    b = fark.getbbox()
    if not b:
        return im
    u = im.crop(b)
    pay = int(max(u.size) * 0.08)
    kenar = max(u.size) + 2 * pay
    t = Image.new('RGB', (kenar, kenar), z)
    t.paste(u, ((kenar - u.width) // 2, (kenar - u.height) // 2))
    return t


def yazitipi(boy, kalin=False):
    for ad in (('segoeuib.ttf', 'arialbd.ttf') if kalin else ('segoeui.ttf', 'arial.ttf')):
        try:
            return ImageFont.truetype(ad, boy)
        except Exception:
            continue
    return ImageFont.load_default()


def main():
    girdi = sys.argv[1]
    kok = sys.argv[2] if len(sys.argv) > 2 else 'guncel-fotograflar'   # yeni urunler: yeni-urunler
    satirlar = list(csv.DictReader(io.open(girdi, encoding='utf-8-sig')))
    marka = os.path.basename(girdi).split('_')[0]
    klasor = os.path.join(kok, marka)
    os.makedirs(klasor, exist_ok=True)

    import json
    try:
        kutu_bekle = json.load(open(os.path.join('analiz', 'guncel', 'kutu_bekle.json'), encoding='utf-8'))
    except Exception:
        kutu_bekle = {}
    bekleyen = [s for s in satirlar if s['urun_id'] in kutu_bekle]
    satirlar = [s for s in satirlar if s['urun_id'] not in kutu_bekle]
    liste, kucukler, renkli = [], [], []
    for s in satirlar:
        ad = s['uygulamadaki_ad'].strip()
        hedef = dosya_adi(ad) + '.jpg'
        duz = os.path.join('analiz', 'guncel', 'duzeltme', s['urun_id'] + '.jpg')
        if os.path.exists(duz):   # elle duzeltilmis (kutusu ayrilmis) fotograf her zaman oncelikli
            s['foto'] = duz
            s['not'] = ((s.get('not') or '') + '. Kutu/ikinci urun ayrilip yalniz urun kirpildi').strip('. ')
        try:
            im = beyaza(oku(s['foto'].strip()))
            bz = zemini_beyazlat(im)
            if bz is None:
                renkli.append(s)
                continue
            im = cercevele(bz)
        except Exception as e:
            print('  ! alinamadi:', ad, e)
            continue
        im.save(os.path.join(klasor, hedef), 'JPEG', quality=92)
        liste.append({'Dosya': hedef, 'Uygulamadaki ad': ad,
                      'Raftaki adi (Turkiye)': s['raftaki_ad'], 'Fotograf kaynagi': s['kaynak'],
                      'Fotograf adresi': s['foto'] if s['foto'].startswith('http') else '',
                      'Urun sayfasi': s['urun_sayfasi'], 'Urun kimligi': s['urun_id'],
                      'Not': s.get('not', ''), 'Boyut': '%dx%d' % im.size})
        k = im.copy()
        k.thumbnail((230, 230))
        kucukler.append((ad, s['raftaki_ad'], k))
        print('  +', hedef)

    # bu secimde artik olmayan (onceki turdan kalmis) fotograflari kaldir
    gecerli = {x['Dosya'] for x in liste}
    for eski in os.listdir(klasor):
        if eski.lower().endswith('.jpg') and eski not in gecerli:
            os.remove(os.path.join(klasor, eski))
            print('  - kaldirildi:', eski)

    for s in renkli:
        kutu_bekle[s['urun_id']] = 'Bulunan tek temiz fotoğraf renkli zeminde; beyaz zeminli fotoğrafı yok (zemini beyaza çevirmek ürün rengini bozuyor)'
    bekleyen += renkli
    # kutusuz temiz fotografi bulunamayanlar bekleyenlere (format kurali: yalniz urun, kutu yok)
    if bekleyen:
        yol_b = os.path.join(klasor, '_bekleyenler.csv')
        eski = list(csv.reader(io.open(yol_b, encoding='utf-8-sig'))) if os.path.exists(yol_b) else [['Uygulamadaki ad', 'Ürün kimliği', 'Neden bekliyor', 'Ne gerekiyor']]
        var = {r[1] for r in eski[1:] if len(r) > 1}
        for s in bekleyen:
            if s['urun_id'] not in var:
                eski.append([s['uygulamadaki_ad'], s['urun_id'], kutu_bekle[s['urun_id']], 'Kutusuz temiz fotoğraf bulunacak'])
        with io.open(yol_b, 'w', encoding='utf-8-sig', newline='') as f:
            csv.writer(f).writerows(eski)
        print('  bekleyenlere alindi (kutulu):', len(bekleyen))

    if not liste:             # teslim edilen fotograf yok (hepsi bekliyor)
        if os.path.exists(os.path.join(klasor, '_liste.csv')):
            os.remove(os.path.join(klasor, '_liste.csv'))
        print('->', klasor, ' (0 fotograf)')
        return
    with io.open(os.path.join(klasor, '_liste.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(liste[0].keys()))
        w.writeheader()
        w.writerows(liste)

    # kontrol sayfasi: her fotograf adiyla
    sutun, hucre, etiket = 6, 250, 70
    satir = -(-len(kucukler) // sutun)
    t = Image.new('RGB', (sutun * hucre, 50 + satir * (hucre + etiket)), (255, 255, 255))
    c = ImageDraw.Draw(t)
    c.text((12, 12), '%s - guncel fotograflar (%d urun)' % (marka, len(kucukler)),
           fill=(15, 15, 15), font=yazitipi(20, True))
    f1, f2 = yazitipi(13, True), yazitipi(12)
    for i, (ad, raf, k) in enumerate(kucukler):
        x, y = (i % sutun) * hucre, 50 + (i // sutun) * (hucre + etiket)
        t.paste(k, (x + (hucre - k.width) // 2, y + (hucre - k.height) // 2))
        c.rectangle([x + 2, y, x + hucre - 3, y + hucre + etiket - 4], outline=(215, 215, 215))
        sat, satlar = '', []
        for kel in ad.replace(marka + ' ', '', 1).split():
            d = (sat + ' ' + kel).strip()
            if c.textlength(d, font=f1) > hucre - 14 and sat:
                satlar.append(sat)
                sat = kel
            else:
                sat = d
        satlar.append(sat)
        for j, l in enumerate(satlar[:3]):
            c.text((x + 7, y + hucre + 2 + j * 16), l, fill=(20, 20, 20), font=f1)
        if raf:
            c.text((x + 7, y + hucre + 2 + min(3, len(satlar)) * 16), ('raf: ' + raf)[:40],
                   fill=(110, 110, 110), font=f2)
    t.save(os.path.join(klasor, '_kontrol_sayfasi.png'))
    print('-> %s  (%d fotograf)' % (klasor, len(liste)))


if __name__ == '__main__':
    main()
