# -*- coding: utf-8 -*-
"""Kaynak sayfalarindaki Turkce metinden urun detayi cikarir.

Shopify magazalarinin products.json'u body_html tasir; icinde
OZELLIK / KULLANIM / ICERIK bolumleri hazir duruyor. Kart tiklanınca
gosterilecek bilgi buradan gelir - ek bir servise, API'ye, ucrete gerek yok.

Cikti: analiz/detaylar.json
    {urun_id: {ozet, ozellik[], kullanim, icindekiler[], uyarilar[],
               tam_ad, boyut, kaynak, kaynak_url}}
"""
import sys, json, re, html, io
from collections import defaultdict
sys.path.insert(0, 'analiz')
from ortak import load_korendy, load_catalog, fold

BASLIKLAR = ['ÖZELLİK', 'KULLANIM', 'İÇERİK', 'DAHASI', 'FAYDA', 'UYARI',
             'ÖNE ÇIKAN ÖZELLİKLER', 'EDİTÖRÜN NOTU', 'NASIL KULLANILIR']
BAS_RE = re.compile(r'^(%s)\s*:?\s*$' % '|'.join(map(re.escape, BASLIKLAR)), re.I)

# INCI listesi mi? Kozmetikte neredeyse her formulde gecen adlar.
INCI_IPUCU = re.compile(
    r'\b(aqua|water|glycerin|butylene glycol|propanediol|dimethicone|'
    r'phenoxyethanol|niacinamide|sodium hyaluronate|cetearyl alcohol|parfum|fragrance)\b', re.I)


def metne(h):
    t = re.sub(r'<(br|/p|/div|/li|/h\d|/tr)[^>]*>', '\n', h, flags=re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = html.unescape(t).replace(' ', ' ')
    return [' '.join(l.split()) for l in t.split('\n') if l.strip()]


def bolumle(satirlar):
    """Metni baslik basliga ayirir."""
    b, ad = defaultdict(list), '_bas'
    for l in satirlar:
        m = BAS_RE.match(l)
        if m:
            ad = m.group(1).upper()
            continue
        b[ad].append(l)
    return b


def inci_ayikla(satirlar):
    """Icerik bolumundeki INCI listesini virgullu diziye cevirir."""
    for l in satirlar:
        if l.count(',') >= 5 and INCI_IPUCU.search(l):
            ham = [x.strip(' .') for x in l.split(',')]
            return [x for x in ham if 1 < len(x) < 90]
    return []


TITLE_RE = re.compile(r'^\s*(.+?)\s*-\s*(.+?)\s*(?:\(([^)]*)\))?\s*'
                      r'((?:\d+[.,]?\d*\s?(?:ml|gr|g|adet|ad\.?|li|lu))?)\s*'
                      r'(?:\(%.*?\))?\s*$', re.I)


def basligi_coz(t):
    """'Marka - Ingilizce Ad (Turkce aciklama) 30ml' -> parcalari."""
    m = TITLE_RE.match(t)
    if not m:
        return {'marka': '', 'ad': t.strip(), 'ozet': '', 'boyut': ''}
    return {'marka': (m.group(1) or '').strip(),
            'ad': (m.group(2) or '').strip(),
            'ozet': (m.group(3) or '').strip(),
            'boyut': (m.group(4) or '').strip()}


def detay_cikar(p, kaynak, kok=''):
    sat = metne(p.get('body_html') or '')
    if not sat:
        return None
    b = bolumle(sat)
    bas = basligi_coz(p['title'])
    ozellik = [re.sub(r'^[›»•\-•]\s*', '', l)
               for l in b.get('ÖNE ÇIKAN ÖZELLİKLER', []) + b.get('FAYDA', [])
               if 3 < len(l) < 160]
    if not ozellik:
        ozellik = [re.sub(r'^[›»•\-•]\s*', '', l) for l in sat
                   if l.startswith(('›', '»', '•')) and 3 < len(l) < 160]
    kullanim = ' '.join(b.get('KULLANIM', []) or b.get('NASIL KULLANILIR', []))
    icerik = inci_ayikla(b.get('İÇERİK', []) or sat)
    aciklama = ' '.join((b.get('ÖZELLİK') or b.get('_bas') or [])[:3])
    return {
        'tam_ad': p['title'].strip(),
        'marka': p.get('vendor') or bas['marka'],
        'ad': bas['ad'],
        'boyut': bas['boyut'],
        'ozet': bas['ozet'],
        'aciklama': aciklama[:900],
        'ozellik': ozellik[:8],
        'kullanim': kullanim[:700],
        'icindekiler': icerik,
        'uyarilar': [l for l in b.get('UYARI', []) if len(l) > 10][:4],
        'kaynak': kaynak,
        'kaynak_url': (kok or 'https://korendy.com.tr') + '/products/' + p.get('handle', ''),
    }


def main():
    import glob, os
    kaynaklar = [('Korendy', load_korendy(), 'https://korendy.com.tr')]
    for yol in sorted(glob.glob(os.path.join('kaynak', '*.jsonl'))):
        ad = os.path.splitext(os.path.basename(yol))[0]
        try:
            urunler = load_korendy(yol)
            kok = (urunler[0].get('_store') if urunler else '') or ''
            kaynaklar.append((ad, urunler, kok))
        except Exception as e:
            print('  ! %s: %s' % (yol, e))

    # kaynak adiyla anahtarlanmis detay havuzu
    havuz = {}
    for ad, urunler, kok in kaynaklar:
        n = 0
        for p in urunler:
            d = detay_cikar(p, ad, kok)
            if d:
                havuz[(ad, p['handle'])] = d
                n += 1
        print('%-14s %5d urun, %5d detay' % (ad, len(urunler), n))

    # eslesmis fotograflar uzerinden urun kimligine bagla
    baglanti = {}
    try:
        for x in json.load(open('analiz/yeni_fotograflar.json', encoding='utf-8')):
            h = x['urun_url'].rstrip('/').split('/products/')[-1]
            if (x['kaynak'], h) in havuz:
                baglanti[x['id']] = havuz[(x['kaynak'], h)]
    except FileNotFoundError:
        pass
    try:
        for x in json.load(open('2-korendy-eslesmeleri-uygulandi.json', encoding='utf-8')):
            for (k, h), d in havuz.items():
                if k == 'Korendy' and d['tam_ad'] == x['kaynakAdi']:
                    baglanti[x['id']] = d
                    break
    except FileNotFoundError:
        pass

    cat = load_catalog()
    json.dump(baglanti, open('analiz/detaylar.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)

    tam = sum(1 for d in baglanti.values() if d['kullanim'] and d['icindekiler'])
    print()
    print('KATALOG            : %d urun' % len(cat))
    print('detay baglanan     : %d  (%%%.0f)' % (len(baglanti), 100 * len(baglanti) / len(cat)))
    print('  kullanim + icerik: %d' % tam)
    print('  ortalama icerik  : %.0f bilesen' % (
        sum(len(d['icindekiler']) for d in baglanti.values()) / max(1, len(baglanti))))
    print('  boyut bilgisi    : %d urun' % sum(1 for d in baglanti.values() if d['boyut']))
    print()
    print('-> analiz/detaylar.json')


if __name__ == '__main__':
    main()
