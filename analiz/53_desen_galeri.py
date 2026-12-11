# -*- coding: utf-8 -*-
"""Elle yazilmis ilan desenleriyle (kayit -> duzenli ifade) Turkiye magaza ilanlarini bulur,
fotograflarini indirir ve secim icin numarali kontrol sayfalari cizer.

    python analiz/53_desen_galeri.py "<Marka>" analiz/guncel/esleme/<Marka>_desen.txt

Desen dosyasi: '<id6> <duzenli ifade>' (ilan adresinde aranir, buyuk/kucuk harf duyarsiz).
Cikti:
    analiz/guncel/<slug>_d/<id6>/<ilan no>_<magaza>/<foto no>.*   fotograflar
    analiz/guncel/<slug>_d/ilanlar.json                              id6 -> [{no, magaza, adres}]
    analiz/guncel/<slug>_d/sayfa_N.png                               kontrol sayfalari
Eczane ilanlarinda (-K kucuk resim) buyuk boy (-B) indirilir.
"""
import sys, os, io, re, json, glob, importlib.util, urllib.request, concurrent.futures as cf
from PIL import Image, ImageDraw, ImageFont

UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/130.0 Safari/537.36')}
ILAN, FOTO = 6, 4


def al(u, y):
    if os.path.exists(y) and os.path.getsize(y):
        return 1
    for n in range(4):
        try:
            v = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
            if v:
                open(y, 'wb').write(v)
                return 1
        except Exception:
            import time
            time.sleep(2 * (n + 1))
    return 0


def sayfa_gorselleri(loc):
    """Ilan sayfasindan urunun kendi buyuk fotograflarini cikarir (ticimax: -O orijinal, /buyuk/)."""
    try:
        h = urllib.request.urlopen(urllib.request.Request(loc, headers=UA), timeout=40).read().decode('utf-8', 'ignore')
    except Exception:
        return []
    son = loc.rstrip('/').split('/')[-1].split('.html')[0]
    u = re.findall(r'https://[^\x22\x27\s&]+?-O\.(?:jpe?g|png|webp)', h)
    u = [x for x in u if x.split('/')[-1].startswith(son[:40])]
    if not u:
        u = [x for x in re.findall(r'https://static\.ticimax\.cloud/\d+/uploads/urunresimleri/buyuk/[^\x22\x27\s]+?\.(?:jpe?g|png|webp)', h)
             if x.split('/')[-1][:20] == son[:20]]
    if not u:
        og = re.search(r'og:image" content="([^"]+)', h) or re.search(r'content="([^"]+)" property="og:image', h)
        u = [og.group(1)] if og else []
    return list(dict.fromkeys(u))


def main():
    marka, dosya = sys.argv[1], sys.argv[2]
    spec = importlib.util.spec_from_file_location('m40', 'analiz/40_marka_kaynak.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    pat = m.marka_deseni(marka)
    S = [x for x in m.magazalar() if pat.search(m.sade(x[2])) or pat.search(m.sade(x[1].rstrip('/').split('/')[-1]))]
    kok = sys.argv[3] if len(sys.argv) > 3 else 'analiz/guncel/%s_d' % m.sade(marka)
    os.makedirs(kok, exist_ok=True)
    ilan, isler = {}, []
    for l in io.open(dosya, encoding='utf-8'):
        if not l.strip() or l.startswith('#'):
            continue
        k, d = l.strip().split(' ', 1)
        r = re.compile(d, re.I)
        bul, gor = [], set()
        for mg, loc, slug, imgs in S:
            if (r.search(loc) or r.search(slug)) and loc not in gor:
                gor.add(loc)
                bul.append((mg, loc, imgs))
        ilan[k] = []
        for i, (mg, loc, imgs) in enumerate(bul[:ILAN]):
            ilan[k].append({'no': i + 1, 'magaza': mg, 'adres': loc})
            if mg in ('dermokozmetika', 'dermomarket', 'dermolist', 'dermoeczanem') or not imgs:
                imgs = sayfa_gorselleri(loc) or imgs
            for j, u in enumerate(imgs[:FOTO]):
                u = re.sub(r'-K\.(jpe?g|webp|png)$', r'-B.\1', u)
                ext = os.path.splitext(u.split('?')[0])[1] or '.jpg'
                kl = '%s/%s/%d_%s' % (kok, k, i + 1, mg)
                os.makedirs(kl, exist_ok=True)
                isler.append((u, '%s/%d%s' % (kl, j + 1, ext)))
    json.dump(ilan, io.open(kok + '/ilanlar.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with cf.ThreadPoolExecutor(8) as ex:
        n = sum(ex.map(lambda t: al(*t), isler))
    print('indirilen %d/%d' % (n, len(isler)))
    # kontrol sayfalari: her kayit bir satir, her fotograf kucuk resim + etiket (ilan_foto boyut)
    f = ImageFont.truetype('segoeuib.ttf', 13)
    HUC, SUT, SAY = 150, 12, 10
    ks = list(ilan)
    for p in range(0, len(ks), SAY):
        par = ks[p:p + SAY]
        t = Image.new('RGB', (190 + SUT * HUC, len(par) * (HUC + 20)), 'white')
        d = ImageDraw.Draw(t)
        for i, k in enumerate(par):
            y = i * (HUC + 20)
            d.text((4, y + 4), k, fill=(200, 0, 0), font=f)
            fs = sorted(glob.glob('%s/%s/*/*' % (kok, k)))[:SUT]
            if not fs:
                d.text((4, y + 24), 'ilan yok', fill=(120, 120, 120), font=f)
            for j, y_ in enumerate(fs):
                try:
                    im = Image.open(y_)
                    bo = im.size
                    im = im.convert('RGB')
                    im.thumbnail((HUC - 6, HUC - 6))
                except Exception:
                    continue
                x = 190 + j * HUC
                t.paste(im, (x + 3, y + 3))
                et = '%s_%s %dx%d' % (os.path.basename(os.path.dirname(y_)).split('_')[0], os.path.splitext(os.path.basename(y_))[0], bo[0], bo[1])
                d.text((x + 3, y + HUC + 2), et, fill=(0, 0, 0), font=f)
        t.save('%s/sayfa_%d.png' % (kok, p // SAY + 1))
    print('sayfa', -(-len(ks) // SAY))


if __name__ == '__main__':
    main()
