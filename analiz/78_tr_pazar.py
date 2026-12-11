# -*- coding: utf-8 -*-
"""Şeyma kurali "Türkiye pazari": fotografi Turkiye disindaki bir siteden alinmis teslimli uygulama urunlerinin
Turkiye magazalarinda (site haritalari + Korendy) satilip satilmadigini ad benzerligiyle kontrol eder.

    python analiz/78_tr_pazar.py
Cikti: analiz/guncel/_tr_pazar.csv (marka, urun_id, ad, foto_kaynagi, sayfa_alani, tr_eslesme, en_iyi_tr_ilan, skor)
skor: urun adindaki anlamli kelimelerin TR ilaninda bulunma orani (marka kelimeleri haric). >= 0.75 'var', 0.5-0.75 'belki', altı 'yok'.
"""
import csv, io, glob, os, re, json, urllib.parse, importlib.util, collections

s = importlib.util.spec_from_file_location('m40', 'analiz/40_marka_kaynak.py')
m40 = importlib.util.module_from_spec(s)
s.loader.exec_module(m40)
sade = m40.sade
TRK = ('trendyol', 'gratis', 'watsons', 'rossmann', 'korendy', 'dermoeczanem', 'narecza', 'dermolist', 'dermomarket', 'sevil',
       'cosmetica', 'dermokozmetika', 'hepsiburada', 'eczane', 'flavus', 'boyner', 'beymen', 'sephora')
BOS = set('ml gr g the and with for of in face facial cream krem serum spf pa yuz icin ve ile mini travel size new'.split())
U = {r['urun_id']: r for r in csv.DictReader(io.open('urunler.csv', encoding='utf-8-sig'))}
ilan = collections.defaultdict(list)          # marka deseni -> TR ilan slug'lari
MG = m40.magazalar()
kor = json.load(open('kaynak/guncel_2026-10-25/korendy_products.json', encoding='utf-8'))['products']
out = []
for f in glob.glob('guncel-fotograflar/*/_liste.csv'):
    for r in csv.DictReader(io.open(f, encoding='utf-8-sig')):
        k = r['Urun kimligi']
        if k not in U:
            continue
        host = urllib.parse.urlparse(r['Urun sayfasi']).netloc.lower()
        if host.endswith('.tr') or any(t in host for t in TRK):
            continue
        marka = U[k]['marka']
        d = m40.marka_deseni(marka)
        if marka not in ilan:
            ilan[marka] = [slug for mg, loc, slug, imgs in MG if d.search(slug)] + \
                          [sade(p['title']) for p in kor if d.search(sade(p['vendor'])) or d.search(sade(p['title']))]
        mk = set(sade(marka).split('-'))
        ks = [w for w in sade(U[k]['urun_adi']).split('-') if w and w not in BOS and w not in mk and not w.isdigit()]
        en, sk = '', 0.0
        for sl in ilan[marka]:
            ws = set(sl.split('-'))
            v = sum(1 for w in ks if w in ws) / max(1, len(ks))
            if v > sk:
                en, sk = sl, v
        es = 'var' if sk >= 0.75 else ('belki' if sk >= 0.5 else 'yok')
        out.append([marka, k, U[k]['urun_adi'], r['Fotograf kaynagi'], host, es, en[:120], round(sk, 2)])
TY = {}                                         # Trendyol aramasi (elle, _tr_pazar_trendyol.txt)
for l in io.open('analiz/guncel/_tr_pazar_trendyol.txt', encoding='utf-8'):
    if l.strip() and not l.startswith('#'):
        k6, v = l.strip().split('|')
        TY[k6] = v
TRM = ('Wiwify', 'Mia Klinika', 'Reshlab')       # Türk markalari: kendi sitelerinde satiliyor
for x in out:
    if x[5] == 'var':
        son = 'var'
    elif x[0] in TRM:
        son = 'var (Türk markası, kendi sitesinde)'
    elif TY.get(x[1][:6]) == 'var':
        son = 'var (Trendyol)'
    elif TY.get(x[1][:6]) == 'yok':
        son = 'yok'
    else:
        son = 'kontrol edilmedi'
    x.append(son)
out.sort(key=lambda x: (x[5], x[0], x[2]))
with io.open('analiz/guncel/_tr_pazar.csv', 'w', encoding='utf-8-sig', newline='') as fo:
    w = csv.writer(fo)
    w.writerow(['marka', 'urun_id', 'ad', 'foto_kaynagi', 'sayfa_alani', 'tr_eslesme', 'en_iyi_tr_ilan', 'skor', 'tr_sonuc'])
    w.writerows(out)
print(len(out), collections.Counter(x[5] for x in out))
print(collections.Counter(x[8] for x in out), collections.Counter(x[0] for x in out if x[8] == 'yok').most_common())
