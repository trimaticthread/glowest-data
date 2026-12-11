# -*- coding: utf-8 -*-
"""Adi degisen urunlere, yeni adiyla teslim edilmis kaydin fotografini baglar.

    python analiz/70_ad_degisti_kopya.py
Liste asagida: (eski kayit id6, yeni adli teslimli kayit id6).
Yeni kaydin teslim fotografi yd_temiz/'e alt cizgili adla kopyalanir (46'da F yolu bosluk icermemeli) ve
eski kayit icin secim dosyasina F satiri yazilir (46 markasi) ya da _secim.csv'ye satir eklenir (csv markasi).
Ad degisikligi analiz/guncel/ai_mod/ad_degisti.json'a yazilir (66 raporu okur).
"""
import io, csv, glob, os, re, json, shutil

ESLE = [('3wJ0uP', 'TvKpeZ'), ('uIBuKK', 'TWC0Bf'), ('jFSMbO', 'RiaWHP'), ('DQgOA2', 'UC3a6f')]
U = {r['urun_id']: r for r in csv.DictReader(io.open('urunler.csv', encoding='utf-8-sig'))}
ID = lambda s: [i for i in U if i.startswith(s)][0]
T = {}
for f in glob.glob('guncel-fotograflar/*/_liste.csv'):
    for r in csv.DictReader(io.open(f, encoding='utf-8-sig')):
        T[r['Urun kimligi']] = (os.path.join(os.path.dirname(f), r['Dosya']), r)
sad = lambda m: re.sub(r'[\/:*?"<>|_]+', '-', m).rstrip('.')
AD = 'analiz/guncel/ai_mod/ad_degisti.json'
kayit = json.load(open(AD, encoding='utf-8')) if os.path.exists(AD) else {}
for e6, y6 in ESLE:
    e, y = ID(e6), ID(y6)
    src, r = T[y]
    hedef = 'analiz/guncel/yd_temiz/%s.jpg' % re.sub(r'\W+', '_', U[y]['marka'] + ' ' + U[y]['urun_adi']).strip('_')
    shutil.copyfile(src, hedef)
    marka = U[e]['marka']
    txt = 'analiz/guncel/esleme/%s_secim.txt' % re.sub(r'[^A-Za-z]', '', marka)
    not_ = '%s (ürünün adı değişti; eski adı: %s)' % (r['Raftaki adi (Turkiye)'], U[e]['urun_adi'])
    if os.path.exists(txt):
        L = io.open(txt, encoding='utf-8').read().split('\n')
        L = [l for l in L if not l.startswith(e6 + ' ')]
        L.insert(L.index('[sec]') + 1, '%s F%s@%s 0 %s' % (e6, hedef, r['Urun sayfasi'], not_))
        io.open(txt, 'w', encoding='utf-8').write('\n'.join(L))
    else:
        p = 'analiz/guncel/%s_secim.csv' % sad(marka)
        R = list(csv.reader(io.open(p, encoding='utf-8-sig')))
        R = [x for x in R if x[0] != e] + [[e, U[e]['urun_adi'], r['Raftaki adi (Turkiye)'], r['Fotograf kaynagi'], hedef, r['Urun sayfasi'],
                                             'Ürünün adı değişti; yeni adı: %s' % U[y]['urun_adi']]]
        csv.writer(io.open(p, 'w', encoding='utf-8-sig', newline='')).writerows(R)
        b = 'guncel-fotograflar/%s/_bekleyenler.csv' % sad(marka)
        B = [x for x in csv.reader(io.open(b, encoding='utf-8-sig')) if len(x) < 2 or x[1] != e]
        csv.writer(io.open(b, 'w', encoding='utf-8-sig', newline='')).writerows(B)
    kayit[e] = {'eski_ad': U[e]['urun_adi'], 'yeni_ad': U[y]['urun_adi'], 'yeni_kayit': y, 'kaynak': 'Google AI Modu + yeni adlı kaydın teslim fotoğrafı'}
    print(e6, '->', y6, os.path.exists(txt) and 'txt' or 'csv', hedef)
json.dump(kayit, open(AD, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
