# -*- coding: utf-8 -*-
"""Google AI Modu sorgularindan ve magaza dogrulamasindan bekleyen kayitlar icin kesin kategori uretir.

    python analiz/69_ai_kararlar.py
Girdi : analiz/guncel/_satista_degil.json      (sorgulanan 'satista degil' kayitlari, markaya gore)
        analiz/guncel/ai_mod/sorgular.json      (AI sorgulari; 'urunler' = sorgudaki sirayla urun kimlikleri)
        analiz/guncel/ai_mod/sonuclar.txt       (AI'nin 'kalkti' DISINDA verdigi cevaplar: marka|sorgu|sira|durum|yeni ad|magaza)
        analiz/guncel/ai_mod/dogrulama.json     (elle dogrulama: id -> {sonuc, yeni_ad, kaynak, not})
Cikti : analiz/guncel/ai_mod/kararlar.json      (60_bekleyen_ana.py okur)
Kural : AI'nin 'satista' demesi tek basina yetmez; Turkiye magazasinda bulunamayan urun 'yurt_disi' ya da 'uretimden_kalkti' sayilir.
"""
import io, json, re, csv

G = json.load(open('analiz/guncel/_satista_degil.json', encoding='utf-8'))
Q = json.load(open('analiz/guncel/ai_mod/sorgular.json', encoding='utf-8'))
D = json.load(open('analiz/guncel/ai_mod/dogrulama.json', encoding='utf-8'))
B = {r['urun_id']: r for r in csv.DictReader(io.open('analiz/guncel/_bekleyen_ana.csv', encoding='utf-8-sig'))}
SORGULANAN = {'The Ordinary': [x['id'] for x in G['The Ordinary']]}
YAPILAN = {0, 1, 2, 3, 4, 5, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 37}   # calistirilan sorgu numaralari

ai = {}
for l in io.open('analiz/guncel/ai_mod/sonuclar.txt', encoding='utf-8'):
    if l.startswith('#') or not l.strip():
        continue
    m, p, s, d, y, mg = l.rstrip('\n').split('|')
    if s == '*':
        for k in Q[int(p)]['urunler']:
            ai.setdefault(k, (d, y, mg))
        continue
    ids = SORGULANAN['The Ordinary'] if m == 'The Ordinary' else Q[int(p)]['urunler']
    ai[ids[int(s) - 1]] = (d, y, mg)

sorgu_ids = set(SORGULANAN['The Ordinary'])
for i in YAPILAN:
    sorgu_ids |= set(Q[i]['urunler'])

K = {}
KAYNAK = 'Google AI Modu (Ekim 2026)'
for marka, L in G.items():
    for x in L:
        k = x['id']
        neden0 = B[k]['neden'] if k in B else ''
        if k in D:                                   # elle dogrulanan
            d = D[k]
            K[k] = {'kategori': d['kategori'], 'neden': d['neden'], 'gereken': d.get('gereken', ''),
                    'eski_ad': d.get('eski_ad', ''), 'yeni_ad': d.get('yeni_ad', '')}
        elif 'pazarı ürünü' in neden0:
            K[k] = {'kategori': 'yurt_disi', 'neden': neden0, 'gereken': "Türkiye'de satılmadığı için o ülkenin resmi sitesinden"}
        elif k in ai:
            durum, yeni, mg = ai[k]
            if re.search(r'yurt dışı', durum, re.I):
                K[k] = {'kategori': 'yurt_disi', 'neden': "Türkiye'de satılmıyor; yalnız yurt dışında satışta (%s: %s)" % (KAYNAK, yeni),
                        'gereken': 'O ülkenin resmi sitesinden'}
            elif re.search(r'benzer|muadil|\?', durum, re.I):
                K[k] = {'kategori': 'karar', 'neden': 'Bu adla ürün artık yok; %s Türkiye karşılığı olarak "%s" öneriyor (aynı ürün olduğu kesin değil)' % (KAYNAK, yeni),
                        'gereken': 'Teyit: önerilen ürün kayıt yerine kullanılsın mı?', 'yeni_ad': yeni}
            else:   # AI 'satista' / 'adi degisti' dedi ama Turkiye magazasinda bulunamadi (bulunanlar D'de)
                K[k] = {'kategori': 'yurt_disi', 'neden': "%s satışta diyor (%s) ama Türkiye mağazalarında (Gratis, Watsons, Rossmann, eczaneler, Korendy, Trendyol) bulunamadı" % (KAYNAK, yeni),
                        'gereken': 'Yurt dışı resmi siteden'}
        elif k in sorgu_ids:
            K[k] = {'kategori': 'uretimden_kalkti', 'neden': 'Üretimden kalktı / satışı durduruldu (%s; Türkiye mağazalarında ve markanın resmi sitesinde de yok)' % KAYNAK,
                    'gereken': 'Uygulamada tutulsun mu?'}
for k, d in D.items():                               # sorgu disi kalan elle dogrulananlar
    if k not in K:
        K[k] = {'kategori': d['kategori'], 'neden': d['neden'], 'gereken': d.get('gereken', ''),
                'eski_ad': d.get('eski_ad', ''), 'yeni_ad': d.get('yeni_ad', '')}
json.dump(K, open('analiz/guncel/ai_mod/kararlar.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
import collections
print(len(K), dict(collections.Counter(v['kategori'] for v in K.values())))
