# -*- coding: utf-8 -*-
"""Kalan "Uygun fotoğraf yok" ürünleri için markaların kendi mağaza akışlarından (kaynak/*.jsonl, kaynak/resmi_shop/*.json,
kaynak/resmi_*.json; Shopify products.json biçimi) aday fotoğrafları bulur (27.10.2026).

    python analiz/88_resmi_aday.py
Çıktı: analiz/guncel/gece/resmi_aday.json — 86_aday_indir.py'nin okuduğu biçim (n, q, aday[{sc, ad, url, img[]}]).
Eşleşme: ürün adındaki kelimelerin (marka hariç) başlıkta geçme oranı; deneme/mini boy, set ve 'sample' başlıklar elenir.
"""
import os, io, re, csv, json, glob, unicodedata

L = json.load(open('analiz/guncel/_g7_liste.json', encoding='utf-8'))
idn = {x['i']: n for n, x in enumerate(L)}
R = [r for r in csv.DictReader(io.open('guncel-fotograflar/_BEKLEYENLER_TUMU.csv', encoding='utf-8-sig')) if r['Grup'].startswith('7')]


def norm(s):
    s = unicodedata.normalize('NFKD', s.lower().replace('ı', 'i'))
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return [w for w in re.split(r'[^a-z0-9%+]+', s) if len(w) > 1]


def urunler(o, kaynak):
    if isinstance(o, dict):
        if 'title' in o and 'images' in o and 'handle' in o:
            yield kaynak, o
        for v in o.values():
            yield from urunler(v, kaynak)
    elif isinstance(o, list):
        for v in o:
            yield from urunler(v, kaynak)


P = []
for f in glob.glob('kaynak/*.jsonl') + glob.glob('kaynak/resmi_shop/*.json') + glob.glob('kaynak/resmi_*.json') + glob.glob('kaynak/resmi_kore/*.json'):
    t = io.open(f, encoding='utf-8', errors='ignore').read()
    parcalar = []
    try:
        parcalar = [json.loads(t)]
    except Exception:
        for s in t.splitlines():
            try: parcalar.append(json.loads(s))
            except Exception: pass
    for p in parcalar:
        P.extend(urunler(p, os.path.basename(f)))
ATLA = re.compile(r'sample|deluxe|mini|travel|kit|set\b|bundle|duo|trio|gift|refill', re.I)
print('akistaki urun', len(P))

out = []
for r in R:
    n = idn.get(r['Ürün kimliği'])
    if n is None: continue
    marka = set(norm(r['Marka']))
    qt = [w for w in norm(r['Uygulamadaki ad']) if w not in marka] or norm(r['Uygulamadaki ad'])
    ad = []
    for kay, p in P:
        if ATLA.search(p['title']): continue
        bt = set(norm(p['title']))
        sc = sum(w in bt for w in qt) / len(qt)
        fazla = len(bt - set(qt) - marka)          # başlıkta fazladan kelime: farklı varyant olabilir
        if sc >= 0.75:
            img = [i['src'] for i in p['images'] if isinstance(i, dict) and i.get('src')][:6]
            if img:
                ad.append({'sc': round(sc - 0.02 * fazla, 3), 'ad': kay + ' | ' + p['title'],
                           'url': 'shopify:' + kay + ':' + p['handle'], 'img': img})
    ad.sort(key=lambda a: -a['sc'])
    if ad:
        out.append({'n': n, 'q': r['Marka'] + ' ' + r['Uygulamadaki ad'], 'aday': ad[:3]})
json.dump(out, open('analiz/guncel/gece/resmi_aday.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('aday bulunan urun', len(out), '/', len(R))
