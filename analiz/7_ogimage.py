# -*- coding: utf-8 -*-
"""Fotograf tasimayan site haritalari icin: once esles, SONRA sayfayi ac.

Bazi marka siteleri (bioderma, laroche-posay, avene, garnier) site haritasinda
fotograf vermiyor. Butun sayfalari gezmek yerine once ad eslesmesi yapilir,
yalnizca tutan sayfalar acilip og:image etiketi okunur. 4.480 sayfa yerine
~90 sayfa aciliyor.

Cikti: kaynak/<ad>-og.xml  (2_foto.py bunu normal kaynak olarak gorur)
"""
import sys, os, re, glob, time, json, io, html
import urllib.request, urllib.error
sys.path.insert(0, 'analiz')
from ortak import load_catalog, load_csv, load_gratis, fold, types_of, pcts, spf
import importlib.util

_spec = importlib.util.spec_from_file_location('foto', 'analiz/2_foto.py')
foto = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(foto)

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/126.0 Safari/537.36')
OG = re.compile(
    r'<meta[^>]+(?:property|name)\s*=\s*["\'](?:og:image(?::secure_url)?|twitter:image)["\']'
    r'[^>]+content\s*=\s*["\']([^"\']+)["\']', re.I)
OG2 = re.compile(
    r'<meta[^>]+content\s*=\s*["\']([^"\']+)["\'][^>]+(?:property|name)\s*=\s*'
    r'["\'](?:og:image(?::secure_url)?|twitter:image)["\']', re.I)


def sayfa_getir(url):
    try:
        r = urllib.request.Request(url, headers={
            'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml',
            'Accept-Language': 'tr-TR,tr;q=0.9'})
        with urllib.request.urlopen(r, timeout=25) as f:
            return f.read(400000).decode('utf-8', 'replace')
    except Exception:
        return None


def og_image(h):
    if not h:
        return None
    m = OG.search(h) or OG2.search(h)
    if not m:
        return None
    u = html.unescape(m.group(1)).strip()
    if u.startswith('//'):
        u = 'https:' + u
    return u if u.startswith('https://') else None


def main():
    hedef_ad = sys.argv[1:] or None
    cat = load_catalog()
    rows = {r['urun_id']: r for r in load_csv()}
    try:
        bulunan = {x['id'] for x in json.load(open('analiz/yeni_fotograflar.json', encoding='utf-8'))}
    except FileNotFoundError:
        bulunan = set()

    eksik = []
    for p in cat:
        if (rows.get(p['id'], {}).get('yeni_fotograf_adresi') or '').strip():
            continue
        if p['id'] in bulunan:
            continue
        p['_mv'] = foto.marka_varyantlari(p['brand'])
        p['_tip'] = types_of(p['name'])
        p['_var'] = foto.varyantlar(p['name'])
        p['_pct'] = pcts(p['name'])
        p['_spf'] = spf(fold(p['name']))
        p['_ay'] = foto.ayirt_edici(p['name'], p['brand'])
        eksik.append(p)
    print('Fotografi hala olmayan urun: %d\n' % len(eksik))

    for yol in sorted(glob.glob('kaynak/*.xml')):
        ad = os.path.splitext(os.path.basename(yol))[0]
        if ad.endswith('-og') or (hedef_ad and ad not in hedef_ad):
            continue
        kayitlar = load_gratis(yol)
        fotosuz = [r for r in kayitlar if not r['image']]
        if not fotosuz:
            continue
        print('== %s : %d adres, %d tanesi fotografsiz' % (ad, len(kayitlar), len(fotosuz)))

        try:
            ayar = json.load(open('kaynak/kaynaklar.json', encoding='utf-8'))
        except Exception:
            ayar = {}
        mk = (ayar.get(ad) or {}).get('marka', '')
        kaynak = foto.hazirla([{'kaynak': ad, 'marka': mk,
                                'tam_ad': (mk + ' ' + r['title']).strip(),
                                'ad': r['title'], 'foto': '', 'urun_url': r['url']}
                               for r in fotosuz])
        foto.idf_kur(kaynak)

        # once esles - sayfa acmadan
        adaylar = {}
        for p in eksik:
            en = []
            for s in kaynak:
                if not any(mv in s['_fold'] for mv in p['_mv']):
                    continue
                if foto.gecerli(p, s):
                    continue
                sk = foto.puan(p, s)
                if sk >= foto.ESIK:
                    en.append((sk, s))
            if en:
                en.sort(key=lambda x: -x[0])
                adaylar[p['id']] = en[:2]
        gerekli = {}
        for pid, en in adaylar.items():
            for sk, s in en:
                gerekli.setdefault(s['urun_url'], s)
        print('   eslesen urun: %d  -> acilacak sayfa: %d' % (len(adaylar), len(gerekli)))
        if not gerekli:
            continue

        # yalnizca gerekli sayfalari ac
        cikti, basarili = [], 0
        for i, (url, s) in enumerate(gerekli.items(), 1):
            img = og_image(sayfa_getir(url))
            if img:
                basarili += 1
                cikti.append((url, s['tam_ad'], img))
            if i % 20 == 0 or i == len(gerekli):
                print('   [%d/%d] %d fotograf' % (i, len(gerekli), basarili))
            time.sleep(0.35)

        if not cikti:
            print('   og:image bulunamadi\n')
            continue
        hedef = 'kaynak/%s-og.xml' % ad
        with io.open(hedef, 'w', encoding='utf-8') as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset '
                    'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                    'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n')
            for url, baslik, img in cikti:
                f.write('<url><loc>%s</loc><image:image><image:loc>%s</image:loc>'
                        '</image:image></url>\n' % (html.escape(url), html.escape(img)))
            f.write('</urlset>\n')
        print('   -> %s   %d fotograf\n' % (hedef, len(cikti)))

    print('Bitti. Simdi:  python analiz/2_foto.py')


if __name__ == '__main__':
    main()
