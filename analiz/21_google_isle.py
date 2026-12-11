# -*- coding: utf-8 -*-
"""Google Gorseller'den toplanan urun sayfalarini fotografa cevirir.

Akis
  1 tarayicida Google Gorseller aramasi yapilir, her sonucun kaynak sayfa
    adresi (data-lpage) ve alt metni alinir -> analiz/google_bulgu.jsonl
  2 bu betik o sayfalari acar, og:image etiketini okur
  3 gorseli indirir, ad-dogrulama kapilarindan gecirir
  4 gecenler analiz/google_adaylari.json'a yazilir -> gozle onaya gider

Kaynak onceligi: once markanin kendi sitesi ve TR magazalari, sonra yabanci.

    python analiz/21_google_isle.py
"""
import sys, os, io, re, json, html, time
import urllib.request
import concurrent.futures as cf
sys.path.insert(0, 'analiz')
from ortak import fold, tokens, clean_name, types_of, pcts, spf
import importlib.util

_sp = importlib.util.spec_from_file_location('foto', 'analiz/2_foto.py')
foto = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(foto)

BULGU = 'analiz/google_bulgu.jsonl'
CIKTI = 'analiz/google_adaylari.json'
UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'),
      'Accept': 'text/html,application/xhtml+xml,image/*,*/*;q=0.8',
      'Accept-Language': 'tr-TR,tr;q=0.9,en;q=0.8'}
OG = re.compile(r'<meta[^>]+(?:property|name)\s*=\s*["\'](?:og:image(?::secure_url)?|twitter:image)["\']'
                r'[^>]+content\s*=\s*["\']([^"\']+)["\']', re.I)
OG2 = re.compile(r'<meta[^>]+content\s*=\s*["\']([^"\']+)["\'][^>]+(?:property|name)\s*=\s*'
                 r'["\'](?:og:image(?::secure_url)?|twitter:image)["\']', re.I)

# alan adi onceligi: kucuk sayi once
ONCELIK = {
    'clinique.com.tr': 1, 'theordinary.com': 1, 'deciem.com': 1, 'medik8.com': 1,
    'thepurestsolutions.com': 1, 'maruderm.com': 1, 'cosmed.com.tr': 1,
    'bioderma.com.tr': 1, 'laroche-posay.com.tr': 1, 'loreal-paris.com.tr': 1,
    'garnier.com.tr': 1, 'isntree.com': 1, 'murad.com': 1, 'vichy.com.tr': 1,
    'sevil.com.tr': 2, 'gratis.com': 2, 'dermoeczanem.com': 2, 'narecza.com': 2,
    'dermokozmetika.com.tr': 2, 'cosmetica.com.tr': 2, 'dermolist.com': 2,
    'eczanemix.com': 2, 'rossmann.com.tr': 2, 'watsons.com.tr': 2,
    'korendy.com.tr': 2, 'akakce.com': 3, 'cimri.com': 3, 'trendyol.com': 3,
    'hepsiburada.com': 3, 'pttavm.com': 3, 'beymen.com': 3, 'sephora.com.tr': 2,
}


def oncelik(u):
    a = u.split('/')[2].lower().replace('www.', '') if '://' in u else ''
    for k, v in ONCELIK.items():
        if a.endswith(k):
            return v
    return 5 if a.endswith('.tr') else 6      # bilinmeyen TR > yabanci


def getir(u, n=500000, zaman=22):
    try:
        r = urllib.request.Request(u, headers=UA)
        with urllib.request.urlopen(r, timeout=zaman) as f:
            return f.read(n)
    except Exception:
        return None


def og_image(url):
    ham = getir(url)
    if not ham:
        return None
    h = ham.decode('utf-8', 'replace')
    m = OG.search(h) or OG2.search(h)
    if not m:
        return None
    u = html.unescape(m.group(1)).strip()
    if u.startswith('//'):
        u = 'https:' + u
    return u if u.startswith('http') else None


def ad_tutuyor(urun_ad, marka, alt):
    """Alt metni urunu adlandiriyor mu? Ayirt edici kelimelerin ucte ikisi."""
    ay = {t for t in tokens(clean_name(urun_ad, marka)) if len(t) > 2}
    if not ay:
        return False
    a = set(tokens(fold(alt)))
    tut = sum(1 for t in ay if t in a or any(k.startswith(t[:5]) for k in a if len(k) >= 5))
    return tut / len(ay) >= 0.6


def main():
    if not os.path.exists(BULGU):
        print('%s yok - once tarayicida arama yapilmali' % BULGU); return 1
    cat = {p['id']: p for p in json.load(open('analiz/katalog_temiz.json', encoding='utf-8'))}

    # id -> sonuc listesi
    from collections import defaultdict
    bulgu = defaultdict(list)
    for satir in io.open(BULGU, encoding='utf-8'):
        satir = satir.strip()
        if not satir:
            continue
        try:
            d = json.loads(satir)
        except Exception:
            continue
        for alt, url in d.get('sonuc', []):
            bulgu[d['id']].append((alt, url))
    print('arama yapilmis urun: %d' % len(bulgu))

    # kullanimdaki fotograflar (tekrar atanmasin)
    kullanilan = {x['foto'] for x in
                  json.load(open('analiz/yeni_fotograflar.json', encoding='utf-8'))}

    isler = []
    for pid, liste in bulgu.items():
        p = cat.get(pid)
        if not p:
            continue
        uygun = [(oncelik(u), alt, u) for alt, u in liste if ad_tutuyor(p['name'], p['brand'], alt)]
        uygun.sort()
        if uygun:
            isler.append((pid, uygun[:2]))
    print('adi tutan sonucu olan urun: %d\n' % len(isler))

    def isle(t):
        pid, uygun = t
        for _, alt, url in uygun:
            img = og_image(url)
            if not img or img in kullanilan:
                continue
            ham = getir(img, 4000000)
            if not ham or len(ham) < 2000:
                continue
            return pid, {'alt': alt, 'sayfa': url, 'foto': img, 'bayt': len(ham)}
        return pid, None

    sonuc, n = {}, 0
    with cf.ThreadPoolExecutor(8) as ex:
        for pid, r in ex.map(isle, isler):
            n += 1
            if r:
                sonuc[pid] = r
                kullanilan.add(r['foto'])
            if n % 20 == 0 or n == len(isler):
                print('  %d/%d  bulunan %d' % (n, len(isler), len(sonuc)))

    cikti = []
    for pid, r in sonuc.items():
        p = cat[pid]
        cikti.append({'id': pid, 'marka': p['brand'], 'ad': p['name'],
                      'guven': 'GOOGLE', 'puan': 0.0,
                      'kaynak': r['sayfa'].split('/')[2].replace('www.', ''),
                      'katman': oncelik(r['sayfa']),
                      'kaynak_ad': r['alt'], 'kaynak_tam_ad': r['alt'],
                      'foto': r['foto'], 'urun_url': r['sayfa']})
    cikti.sort(key=lambda x: (x['marka'], x['ad']))
    json.dump(cikti, open(CIKTI, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    from collections import Counter
    print('\nGOOGLE ILE BULUNAN: %d urun' % len(cikti))
    print('  kaynaklara gore:', dict(Counter(x['kaynak'] for x in cikti).most_common(10)))
    print('\n-> %s  (gozle onaya gidecek)' % CIKTI)


if __name__ == '__main__':
    sys.exit(main() or 0)
