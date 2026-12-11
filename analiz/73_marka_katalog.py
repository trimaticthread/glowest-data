# -*- coding: utf-8 -*-
"""Bir markanin Turkiye'de satilan YUZ bakim urunlerini magaza verilerinden toplar, kapsam disini ayiklar, ayni urunu tek satira indirir.

    python analiz/73_marka_katalog.py "<Marka>" [desen]
Kaynaklar: Gratis / Watsons / Rossmann / eczane site haritalari (40_marka_kaynak.magazalar), Korendy urun listesi,
           analiz/guncel/yeni_marka/ek/<marka>.json (tarayicidan toplanan Trendyol / Hepsiburada / Boyner / Beymen / resmi site ilanlari:
           [{"magaza":..,"ad":..,"adres":..,"gorsel":[..]}]).
Cikti : analiz/guncel/yeni_marka/<Marka>_aday.csv  (anahtar, ad, tur, kapsam, magaza sayisi, magazalar, adresler, gorseller)
Kapsam: yuz bakimi (temizleyici, tonik, serum, nemlendirici, gunes, goz, maske, peeling, ped). Vucut, sac, makyaj, dudak, el,
        set/paket ve Şeyma'nin hariç turleri (72_kapsam) "kapsam disi" yazilir.
"""
import sys, os, io, re, csv, json, glob, unicodedata, importlib.util, collections


def yukle(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


m40 = yukle('m40', 'analiz/40_marka_kaynak.py')
m72 = yukle('m72', 'analiz/72_kapsam.py')
sade = m40.sade

TUR = [('Güneş Kremi', r'spf|gunes|sun-?(cream|screen|stick|fluid|serum|milk|essence|gel)|\bsun\b|uv-?(defense|fluid|protect)|fotoprotek|solaire|photoderm'),
       ('Göz Kremi', r'goz|(^|-)eye(-|$)|eye-?cream|contour'),
       ('Temizleyici', r'temizle|cleans|cleanser|foam|kopuk|wash|yikama|jel-?temiz|cleansing|balm-?cleans|sabun|soap|gel-?moussant'),
       ('Tonik', r'tonik|toner|tonic|essence-?toner|losyon-?tonik|skin-?toner'),
       ('Peeling', r'peeling|exfoli|scrub|enzim|enzyme|aha|pha-?'),
       ('Ped', r'(^|-)pad|pedi?(-|$)|pads'),
       ('Maske', r'maske|mask|pack'),
       ('Serum', r'serum|ampul|ampoule|essence|esans|konsantre|concentrate|booster|elixir|drop'),
       ('Nemlendirici', r'krem|cream|nemlendir|moistur|hydrat|jel|gel|lotion|losyon|emulsion|balm|fluid|bakim')]
DISI = re.compile(r'(^|-)(vucut|body|el-kremi|hand|ayak|foot|sac|hair|sampuan|shampoo|deodorant|deo|roll-on|dus|shower|bath|parfum|'
                  r'edt|edp|ruj|lipstick|lip|dudak|maskara|mascara|fondoten|foundation|kapatici|concealer|pudra|allik|blush|far|eyeliner|'
                  r'oje|tiras|shave|after-shave|bebek|baby|kids|cocuk|set|kit|paket|hediye|gift|ikili|2-li|3-lu|2li|3lu|avantaj|'
                  r'bundle|canta|tester|kalem|stick-?ruj|cushion|bb-krem|cc-krem|bronz|self-tan|tan(-|$)|epilasyon|sprey-deo|intim|'
                  r'dis|agiz|kolonya|mendil|wipes|islak|pamuk|aksesuar|firca|brush|sunger)(-|$)')
BOS = set('ml gr g lt l adet ad x mg oz fl yuz face icin for ve and the with ile de da li lu lik luk spf yeni new tr p'.split())


def anahtar(ad, marka_kelime):
    t = re.sub(r'\d+([.,]\d+)?-?(ml|gr|g|lt|l|adet|ad|oz|li|lu|x)\b', ' ', sade(ad).replace('-', ' '))
    t = re.sub(r'\b(p|st|bp)\s?[a-z0-9]{4,}\b', ' ', t)   # magaza kodlari
    ks = [k for k in t.split() if k not in BOS and k not in marka_kelime and not re.fullmatch(r'\d{5,}|[a-z]?\d{6,}', k)]
    return ' '.join(sorted(set(ks)))


def tur(s):
    for t, d in TUR:
        if re.search(d, s):
            return t
    return 'Diğer'


def main():
    marka = sys.argv[1]
    desen = re.compile(sys.argv[2]) if len(sys.argv) > 2 else m40.marka_deseni(marka)
    mk = set(sade(marka).split('-')) | {'co', 'dr'}
    il = []
    for mg, loc, slug, imgs in m40.magazalar():
        if desen.search(slug):
            ad = re.sub(r'-p-[a-z0-9]+$|-\d{6,}$', '', slug.split('?')[0]).replace('-', ' ')
            il.append({'magaza': mg, 'ad': ad, 'adres': loc, 'gorsel': imgs[:3], 'stok': ''})
    kor = 'kaynak/guncel_2026-10-25/korendy_products.json'
    kor = kor if os.path.exists(kor) else 'kaynak/guncel_2026-10-19/korendy_products.json'
    for p in json.load(open(kor, encoding='utf-8'))['products']:
        if desen.search(sade(p['vendor'])) or desen.search(sade(p['title'])):
            il.append({'magaza': 'Korendy', 'ad': p['title'], 'adres': 'https://www.korendy.com.tr/products/' + p['handle'],
                       'gorsel': [i['src'] for i in p['images'][:3]],
                       'stok': 'var' if any(v.get('available') for v in p['variants']) else 'yok'})
    ek = 'analiz/guncel/yeni_marka/ek/%s.json' % sade(marka)
    if os.path.exists(ek):
        il += json.load(open(ek, encoding='utf-8'))
    G = collections.OrderedDict()
    for x in il:
        s = sade(x['ad'])
        k = anahtar(x['ad'], mk)
        if not k:
            continue
        g = G.setdefault(k, {'adlar': [], 'magaza': set(), 'adres': [], 'gorsel': [], 'stok': set()})
        g['adlar'].append(x['ad'])
        g['magaza'].add(x['magaza'])
        g['adres'].append(x['adres'])
        g['gorsel'] += x['gorsel'][:1]
        if x.get('stok'):
            g['stok'].add(x['stok'])
    out = []
    for k, g in G.items():
        ad = max(g['adlar'], key=lambda a: (len(set(sade(a).split('-'))), -len(a)))
        s = sade(' '.join(g['adlar']))
        kp = ''
        if DISI.search(sade(ad)) or DISI.search(sade(g['adlar'][0])):
            kp = 'kapsam dışı (yüz bakımı değil / set)'
        else:
            r = m72.kapsam(ad, ' '.join(g['adlar']))
            if r:
                kp = '%s (%s)' % (r[0], r[1])
        out.append([k, ad, tur(s), kp, len(g['magaza']), ', '.join(sorted(g['magaza'])), ' '.join(g['adres'][:4]),
                    ' '.join(g['gorsel'][:3]), '/'.join(sorted(g['stok']))])
    out.sort(key=lambda r: (bool(r[3]), r[2], r[0]))
    os.makedirs('analiz/guncel/yeni_marka', exist_ok=True)
    yol = 'analiz/guncel/yeni_marka/%s_aday.csv' % sade(marka)
    with io.open(yol, 'w', encoding='utf-8-sig', newline='') as fo:
        w = csv.writer(fo)
        w.writerow(['anahtar', 'ad', 'tur', 'kapsam', 'magaza_sayisi', 'magazalar', 'adresler', 'gorseller', 'korendy_stok'])
        w.writerows(out)
    c = collections.Counter('disi' if r[3] and 'sinirda' not in r[3] else 'ici' for r in out)
    print('%s: ilan %d, grup %d, kapsam ici %d, disi %d -> %s' % (marka, len(il), len(out), c['ici'], c['disi'], yol))


if __name__ == '__main__':
    main()
