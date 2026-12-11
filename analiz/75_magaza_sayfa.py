# -*- coding: utf-8 -*-
"""Gratis ve Rossmann urun sayfalarindan guncel ad, stok durumu ve buyuk fotograf adreslerini ceker.

    python analiz/75_magaza_sayfa.py "<Marka>" [desen]
Adresler site haritalarindan (40_marka_kaynak.magazalar) gelir; yalniz yuz bakimi adaylari (73'un kapsam disi kurali) taranir.
Cikti: analiz/guncel/yeni_marka/sayfa/<marka>.json  [{magaza, adres, ad, stok, gorseller}]  (onceden cekilenler tekrar cekilmez)
stok: schema.org availability (InStock / OutOfStock), sayfa acilmazsa 'yok-sayfa'.
"""
import sys, os, io, re, json, time, urllib.request, html, importlib.util

s = importlib.util.spec_from_file_location('m73', 'analiz/73_marka_katalog.py')
m73 = importlib.util.module_from_spec(s)
sys.argv, arg = sys.argv[:1], sys.argv[1:]
s.loader.exec_module(m73)
marka = arg[0]
desen = re.compile(arg[1]) if len(arg) > 1 else m73.m40.marka_deseni(marka)
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'}
yol = 'analiz/guncel/yeni_marka/sayfa/%s.json' % m73.sade(marka)
os.makedirs(os.path.dirname(yol), exist_ok=True)
eski = {x['adres']: x for x in json.load(open(yol, encoding='utf-8'))} if os.path.exists(yol) else {}
out = []
for mg, loc, slug, imgs in m73.m40.magazalar():
    if mg not in ('Gratis', 'Rossmann') or not desen.search(slug) or m73.DISI.search(slug):
        continue
    if loc in eski:
        out.append(eski[loc])
        continue
    try:
        h = urllib.request.urlopen(urllib.request.Request(loc, headers=UA), timeout=40).read().decode('utf-8', 'replace')
    except Exception as e:
        out.append({'magaza': mg, 'adres': loc, 'ad': slug, 'stok': 'yok-sayfa', 'gorseller': []})
        continue
    t = re.search(r'<title>([^<]+)', h)
    ad = html.unescape(t.group(1)).replace(' - Gratis', '').strip() if t else slug
    st = re.search(r'"availability"\s*:\s*"https?://schema.org/(\w+)"', h)
    im = re.search(r'"image"\s*:\s*(\[[^\]]*\]|"[^"]+")', h)
    g = json.loads(im.group(1)) if im else []
    g = [g] if isinstance(g, str) else g
    out.append({'magaza': mg, 'adres': loc, 'ad': ad, 'stok': st.group(1) if st else '?', 'gorseller': g[:6]})
    time.sleep(0.4)
json.dump(out, open(yol, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
import collections
print(marka, len(out), dict(collections.Counter(x['stok'] for x in out)))
