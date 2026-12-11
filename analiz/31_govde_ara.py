# -*- coding: utf-8 -*-
"""Marka magazasinda ad yerine ACIKLAMA metnine gore eslestirir.

Bazi markalarda katalogdaki ad aslinda bir tarif ("Cilt Tonu Esitleyici
Aydinlatici Su Bazli Nemlendirici") iken magazadaki ad kisa bir pazarlama
adidir ("Cloud Moisturizer"). Ad-token eslestirmesi bunlari hicbir zaman
bulamaz; ama magazanin urun aciklamasinda o tarif kelimeleri aynen gecer.

Bu betik yalniz AYNI MARKA icindeki urunler arasinda calisir, bu yuzden
yanlis markaya kayma riski yoktur. Aday, katalog adindaki ayirt edici
kelimelerin aciklamada ne kadar gectigine gore secilir; en iyi aday
ikinciden belirgin olcude ondeyse kabul edilir.

    python analiz/31_govde_ara.py [esik] [fark] [--yaz]

--yaz  bulunanlari analiz/gorsel_bulgu.txt'e ekler (varsayilan: sadece rapor)
"""
import sys, os, io, json, re, glob, html, unicodedata
from collections import Counter

sys.path.insert(0, 'analiz')

BULGU = 'analiz/gorsel_bulgu.txt'
RAPOR = 'analiz/govde_eslesme.json'

TR = {u'ı': 'i', u'İ': 'i', u'ş': 's', u'Ş': 's', u'ğ': 'g', u'Ğ': 'g',
      u'ü': 'u', u'Ü': 'u', u'ö': 'o', u'Ö': 'o', u'ç': 'c', u'Ç': 'c'}

DURAK = set("""ve ile icin bir bu the and for with a of your you skin cilt urun
urunu daha en cok az her turlu tum tipi tipleri kullanim sonra once gibi
new yeni ml gr g oz adet""".split())


def sade(s):
    s = html.unescape(s or '')
    s = ''.join(TR.get(c, c) for c in s)
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r'[^a-z0-9%+]+', ' ', s)


def kelimeler(s):
    return [t for t in sade(s).split() if len(t) > 2 and t not in DURAK]


def metne(h):
    t = re.sub(r'<[^>]+>', ' ', h or '')
    return html.unescape(t)


def magaza_urunleri():
    """kaynak/*.jsonl -> marka basina [(ad, aciklama, foto, url)]"""
    from ortak import load_korendy
    try:
        ayar = json.load(open('kaynak/kaynaklar.json', encoding='utf-8'))
    except Exception:
        ayar = {}
    markaya = {}
    for yol in sorted(glob.glob('kaynak/*.jsonl')):
        ad = os.path.splitext(os.path.basename(yol))[0]
        zorla = (ayar.get(ad) or {}).get('marka', '')
        try:
            urunler = load_korendy(yol)
        except Exception:
            continue
        for p in urunler:
            if not p.get('images'):
                continue
            marka = zorla or (p.get('vendor') or '')
            if not marka:
                continue
            markaya.setdefault(sade(marka).strip(), []).append({
                'ad': p.get('title', ''),
                'metin': metne(p.get('body_html', '')),
                'foto': p['images'][0]['src'].split('?')[0],
                'url': (p.get('_store', '') + '/products/' + p.get('handle', '')),
            })
    return markaya


def anahtarla(ad):
    """Katalog adindaki her kelimeyi TR/EN esdegerleriyle birlikte dondurur.

    Wiwify gibi markalarda katalog adi Ingilizce, magaza metni Turkce (ya da
    tersi). Sozluk koprusu olmadan hicbiri tutmaz."""
    from sozluk import esdeger
    out = []
    for k in kelimeler(ad):
        out.append({sade(x).strip() for x in esdeger(k)} | {k})
    return out


def puanla(anahtar, aday):
    havuz = set(kelimeler(aday['ad'] + ' ' + aday['metin']))
    if not anahtar:
        return 0.0
    tutan = sum(1 for grup in anahtar if grup & havuz)
    return tutan / float(len(anahtar))


def main():
    yaz = '--yaz' in sys.argv
    sayilar = [a for a in sys.argv[1:] if not a.startswith('--')]
    ESIK = float(sayilar[0]) if sayilar else 0.75
    FARK = float(sayilar[1]) if len(sayilar) > 1 else 0.12
    v = json.load(open('analiz/veri.json', encoding='utf-8'))
    yok = [u for u in v['urunler'] if u['d'] == 'yok']
    markaya = magaza_urunleri()
    print('magazasi olan marka: %d' % len(markaya))

    kullanilan = set()
    sonuc, satirlar = [], []
    for u in yok:
        adaylar = markaya.get(sade(u['m']).strip())
        if not adaylar:
            continue
        anahtar = anahtarla(u["n"])
        if len(anahtar) < 3:
            continue
        puanlar = sorted(((puanla(anahtar, a), a) for a in adaylar),
                         key=lambda x: -x[0])
        en, ikinci = puanlar[0], (puanlar[1] if len(puanlar) > 1 else (0.0, None))
        if en[0] < ESIK or en[0] - ikinci[0] < FARK:
            continue
        if en[1]['foto'] in kullanilan:
            continue
        kullanilan.add(en[1]['foto'])
        sonuc.append({'id': u['i'], 'marka': u['m'], 'katalog_ad': u['n'],
                      'magaza_ad': en[1]['ad'], 'puan': round(en[0], 3),
                      'ikinci': round(ikinci[0], 3), 'foto': en[1]['foto'],
                      'url': en[1]['url']})
        satirlar.append('%s %s' % (u['i'], en[1]['foto']))

    sonuc.sort(key=lambda x: (x['marka'], -x['puan']))
    json.dump(sonuc, open(RAPOR, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('eslesen: %d / %d' % (len(sonuc), len(yok)))
    for r in sonuc[:40]:
        print('  %.2f (%.2f)  %-34s -> %s' % (r['puan'], r['ikinci'],
                                              r['katalog_ad'][:34], r['magaza_ad'][:38]))
    if yaz and satirlar:
        with io.open(BULGU, 'a', encoding='utf-8') as f:
            f.write('\n'.join(satirlar) + '\n')
        print('\n-> %s dosyasina %d satir eklendi' % (BULGU, len(satirlar)))
    else:
        print('\n(yazmak icin --yaz)   rapor: %s' % RAPOR)
    return 0


if __name__ == '__main__':
    sys.exit(main())
