# -*- coding: utf-8 -*-
"""Ana fotoğraf setini temiz tutar: kullanılamayacak ürünlerin fotoğraflarını guncel-fotograflar/'dan
kapsam-disi-fotograflar/'a TAŞIR (silmez), _liste.csv satırlarını da birlikte taşır (26.10.2026).

    python analiz/82_kapsam_ayir.py            # taşı
    python analiz/82_kapsam_ayir.py --geri     # kapsam-disi-fotograflar'daki her şeyi ana sete geri koy

Taşınan dosya: onu kullanan BÜTÜN ürün kayıtları şu nedenlerden birindeyse
  - Şeyma kuralı kesin kapsam dışı (analiz/guncel/_kapsam_disi.csv, seviye=kesin: akne, makyaj temizleme suyu, kağıt maske)
  - Türkiye pazarı: bulunamadı / üretimden kalktı / doğrulanamadı (analiz/guncel/_tr_pazar_ai.csv; yoksa _tr_pazar.csv 'yok')
  - Uygulamada karşılığı yok (kimlik analiz/guncel/_sistem_karsilastirma.csv'de uygulama ürünü olarak geçmiyor)
kapsam-disi-fotograflar/<Marka>/_liste.csv = aynı sütunlar + "Neden". Rapor (66) bu klasörü okur.
"""
import os, io, csv, sys, shutil, glob

A, B = 'guncel-fotograflar', 'kapsam-disi-fotograflar'


def oku(p):
    with io.open(p, encoding='utf-8-sig') as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def yaz(p, alan, satir):
    if not satir:
        if os.path.exists(p):
            os.remove(p)
        return
    with io.open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=alan, extrasaction='ignore')
        w.writeheader(); w.writerows(satir)


if '--geri' in sys.argv:
    n = 0
    for p in glob.glob(os.path.join(B, '*', '_liste.csv')):
        m = os.path.basename(os.path.dirname(p)); _, ss = oku(p)
        pa = os.path.join(A, m, '_liste.csv'); alan, ana = oku(pa) if os.path.exists(pa) else (None, [])
        alan = alan or [k for k in ss[0] if k != 'Neden']
        for s in ss:
            f = os.path.join(B, m, s['Dosya'])
            if os.path.exists(f):
                shutil.move(f, os.path.join(A, m, s['Dosya'])); n += 1
            ana.append({k: s.get(k, '') for k in alan})
        yaz(pa, alan, ana); os.remove(p)
    print('geri alındı:', n, 'dosya'); sys.exit()

UYG = {r['Ürün kimliği'] for r in csv.DictReader(io.open('analiz/guncel/_sistem_karsilastirma.csv', encoding='utf-8-sig')) if r['No']}
KD = {r['urun_id']: r['tur'] for r in csv.DictReader(io.open('analiz/guncel/_kapsam_disi.csv', encoding='utf-8-sig')) if r['seviye'] == 'kesin'}
TR = {r['urun_id']: 'yok' for r in csv.DictReader(io.open('analiz/guncel/_tr_pazar.csv', encoding='utf-8-sig')) if r['tr_sonuc'] == 'yok'}
TAD = {'yurt_disi': "Türkiye'de bulunamadı", 'kalkti': 'üretimden kalktı', 'dogrulanamadi': 'doğrulanamadı'}
TRN = {}
for r in csv.DictReader(io.open('analiz/guncel/_tr_pazar_ai.csv', encoding='utf-8-sig')):
    if r['sonuc'] in TAD:
        TRN[r['urun_id']] = 'Türkiye pazarı: ' + TAD[r['sonuc']]
    TR.pop(r['urun_id'], None)              # AI + mağaza kontrolü sonucu esastır
for k in TR:
    TRN[k] = "Türkiye pazarı: Türkiye'de bulunamadı"


def neden(k):
    if k not in UYG:
        return 'Uygulamada karşılığı yok (birleştirilmiş kopya kaydın ikinci dosyası)'
    if k in KD:
        return 'Şeyma kuralı: ' + KD[k]
    return TRN.get(k)


tas = 0
for p in sorted(glob.glob(os.path.join(A, '*', '_liste.csv'))):
    m = os.path.basename(os.path.dirname(p))
    alan, ss = oku(p)
    dosya = {}
    for s in ss:
        dosya.setdefault(s['Dosya'], []).append(s)
    kal, git = [], []
    for f, L in dosya.items():
        nd = [neden(s['Urun kimligi']) for s in L]
        if all(nd):
            for s, n in zip(L, nd):
                git.append(dict(s, Neden=n))
            os.makedirs(os.path.join(B, m), exist_ok=True)
            if os.path.exists(os.path.join(A, m, f)):
                shutil.move(os.path.join(A, m, f), os.path.join(B, m, f)); tas += 1
        else:
            kal += L
    if git:
        pb = os.path.join(B, m, '_liste.csv')
        _, eski = oku(pb) if os.path.exists(pb) else (None, [])
        yaz(pb, alan + ['Neden'], eski + git)
        yaz(p, alan, kal)
n_a = sum(1 for _ in glob.glob(os.path.join(A, '*', '*.jpg')))
n_b = sum(1 for _ in glob.glob(os.path.join(B, '*', '*.jpg')))
print('taşınan', tas, '| ana sette kalan foto', n_a, '| kapsam dışı klasöründe', n_b)
