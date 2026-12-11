# -*- coding: utf-8 -*-
"""Aday magaza listesini tarar: hangisinde fotografli site haritasi / Shopify ucu var?

    python analiz/9_kaynak_ara.py                 gomulu listeyi tara
    python analiz/9_kaynak_ara.py a.com b.com     verilen adresleri tara
"""
import sys, re, json, urllib.request, concurrent.futures as cf

UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/126.0 Safari/537.36'),
      'Accept': '*/*', 'Accept-Language': 'tr-TR,tr;q=0.9'}

ADAYLAR = """
sephora.com.tr boyner.com.tr beymen.com trendyol.com hepsiburada.com n11.com
watsons.com.tr gratis.com rossmann.com.tr sevil.com.tr cosmetica.com.tr
dermoeczanem.com narecza.com dermokozmetika.com.tr dermomarket.com
eczanemgeldi.com farmasiport.com dermolist.com dermoevi.com dermoveryeri.com
kozmetikadresi.com cildim.com eczanemix.com dermoeczanemiz.com novaeczane.com
dermokozmetiksatis.com eczanevitrini.com dermofarma.com.tr onlinedermo.com
korendy.com.tr oazio.com.tr koreanbeauty.com.tr kbeautyturkiye.com seoulista.com.tr
missha.com.tr thefaceshop.com.tr innisfree.com.tr stylekorean.com.tr
skinmarket.com.tr glowingkorea.com kbeauty.com.tr koreankozmetik.com
theordinary.com.tr deciemtr.com ordinaryturkiye.com
lorealparis.com.tr garnierturkiye.com maybelline.com.tr
avon.com.tr flormar.com.tr goldenrosestore.com
farmaborsa.com ecza1.com eczaneden.com pharmaturk.com
""".split()


def getir(u, n=250000, zaman=14):
    try:
        r = urllib.request.Request(u, headers=UA)
        with urllib.request.urlopen(r, timeout=zaman) as f:
            return f.read(n).decode('utf-8', 'replace')
    except Exception:
        return ''


def shopify(kok):
    t = getir(kok + '/products.json?limit=1', 60000, 12)
    try:
        return len(json.loads(t).get('products', []))
    except Exception:
        return 0


def sitemap(kok):
    """(bulunan yol, urun adresi sayisi, fotografli mi)"""
    for yol in ['/sitemap.xml', '/sitemap_index.xml', '/sitemaps.xml',
                '/sitemap/sitemap.xml', '/media/sitemap.xml']:
        t = getir(kok + yol)
        if not t or '<' not in t:
            continue
        if '<sitemapindex' in t:
            alt = re.findall(r'<loc>([^<]+)</loc>', t)
            urun = [u for u in alt if re.search(r'product|urun', u, re.I)]
            for u in (urun or alt)[:2]:
                t2 = getir(u)
                if t2.count('<loc>'):
                    return yol, t2.count('<loc>'), t2.count('image:loc') > 0
        elif t.count('<loc>'):
            return yol, t.count('<loc>'), t.count('image:loc') > 0
    return None, 0, False


def tara(alan):
    kok = alan if alan.startswith('http') else 'https://www.' + alan
    n = shopify(kok)
    if not n:
        kok2 = kok.replace('https://www.', 'https://')
        n = shopify(kok2)
        if n:
            kok = kok2
    yol, loc, img = sitemap(kok)
    return {'alan': alan, 'kok': kok, 'shopify': n, 'sitemap': yol, 'adres': loc, 'fotografli': img}


def main():
    hedef = sys.argv[1:] or ADAYLAR
    sonuc = []
    with cf.ThreadPoolExecutor(10) as ex:
        for r in ex.map(tara, hedef):
            sonuc.append(r)
            if r['shopify'] or r['fotografli']:
                tip = 'SHOPIFY' if r['shopify'] else 'SITEMAP+FOTO'
                print('%-14s %-28s %s' % (tip, r['alan'], r['kok']))
    print('\n--- tam tablo ---')
    print('%-26s %8s %10s %8s' % ('alan', 'shopify', 'sitemap', 'foto'))
    for r in sorted(sonuc, key=lambda x: (-x['shopify'], not x['fotografli'], -x['adres'])):
        print('%-26s %8s %10s %8s' % (
            r['alan'], r['shopify'] or '-', r['adres'] or '-',
            'VAR' if r['fotografli'] else '-'))
    kullan = [r for r in sonuc if r['shopify'] or r['fotografli']]
    json.dump(kullan, open('analiz/bulunan_kaynaklar.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('\nkullanilabilir: %d  -> analiz/bulunan_kaynaklar.json' % len(kullan))


if __name__ == '__main__':
    main()
