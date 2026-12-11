# -*- coding: utf-8 -*-
"""Uygulamanin canli katalog dokumunu (glowguide-urun-listesi.md) bizim teslim / bekleyen kayitlarimizla karsilastirir.

    python analiz/64_sistem_karsilastir.py <liste.md>
Eslesme marka + urun adi (birebir, buyuk/kucuk harf ve bosluk farki yok sayilir); md'deki '\\|' ve &amp; cozulur.
Cikti: analiz/guncel/_sistem_karsilastirma.csv
"""
import io, csv, re, sys, glob, os, json, html, difflib, unicodedata, collections

B = chr(92)
md = io.open(sys.argv[1], encoding='utf-8').read()
bol = md.split('## Tüm ürünler')[1]
S = []
for l in bol.split('\n'):
    l = l.strip()
    if not re.match(r'\|\s*\d+\s*\|', l):
        continue
    l = l.replace(B + '|', '\x00')
    p = [html.unescape(x.replace('\x00', '|').strip()) for x in l.strip('|').split('|')]
    S.append({'no': int(p[0]), 'marka': p[1], 'ad': p[2], 'kat': p[3], 'gorsel': p[4], 'url': p[5] if len(p) > 5 else ''})

n = lambda s: re.sub(r'\s+', ' ', unicodedata.normalize('NFC', s or '')).strip().lower()
U = list(csv.DictReader(io.open('urunler.csv', encoding='utf-8-sig')))
UK = {}
for r in U:
    UK.setdefault((n(r['marka']), n(r['urun_adi'])), []).append(r['urun_id'])

TES, BEK = {}, {}
for f in glob.glob('guncel-fotograflar/*/_liste.csv'):
    for r in csv.DictReader(io.open(f, encoding='utf-8-sig')):
        TES[r['Urun kimligi']] = (os.path.basename(os.path.dirname(f)), r['Dosya'], r['Fotograf kaynagi'], r['Raftaki adi (Turkiye)'])
for r in csv.DictReader(io.open('analiz/guncel/_bekleyen_ana.csv', encoding='utf-8-sig')):
    BEK[r['urun_id']] = (r['kategori'], r['neden'], r['gereken'])

satir = []
for s in S:
    ids = UK.get((n(s['marka']), n(s['ad'])), [])
    benzer = ''
    if not ids:
        ad = [r for r in U if r['marka'] == s['marka']]
        m = []   # bulanik eslesme yanlis urune goturuyor (SPF15 vs SPF30); yalniz birebir
        if m:
            r = [r for r in ad if n(r['urun_adi']) == m[0]][0]
            ids, benzer = [r['urun_id']], r['urun_adi']
    k = ids[0] if ids else ''
    if not k:
        durum, ayr = 'KATALOGDA YOK', 'Uygulamada var ama bizim çalışma listemizde (urunler.csv) yok; hiç aranmadı'
    elif k in TES:
        durum, ayr = 'FOTOĞRAF HAZIR', '%s / %s (kaynak: %s)' % TES[k][:3]
    elif k in BEK:
        durum, ayr = 'BEKLİYOR: ' + BEK[k][0], BEK[k][1]
    else:
        durum, ayr = 'TAKİPTE DEĞİL', ''
    satir.append([s['no'], s['marka'], s['ad'], k, benzer, durum, ayr])
sid = {r[3] for r in satir if r[3]}
fazla = [r for r in U if r['urun_id'] not in sid]
with io.open('analiz/guncel/_sistem_karsilastirma.csv', 'w', encoding='utf-8-sig', newline='') as fo:
    w = csv.writer(fo)
    w.writerow(['No', 'Marka', 'Uygulamadaki ad', 'Ürün kimliği', 'Benzer adla eşleşti', 'Durum', 'Ayrıntı'])
    w.writerows(satir)
    for r in fazla:
        w.writerow(['', r['marka'], r['urun_adi'], r['urun_id'], '',
                    'UYGULAMADA YOK' + (' (fotoğrafı hazır)' if r['urun_id'] in TES else ''),
                    'Bizim listede var ama 18 Ekim dökümünde yok (silinmiş ya da adı değişmiş olabilir)'])
c = collections.Counter(r[5].split(':')[0] for r in satir)
print('sistem', len(S), dict(c), '| benzer adla', sum(1 for r in satir if r[4]), '| uygulamada yok', len(fazla),
      '(teslimli %d)' % sum(1 for r in fazla if r['urun_id'] in TES))
for r in satir:
    if r[4] or r[5] in ('KATALOGDA YOK', 'TAKİPTE DEĞİL'):
        print(' ', r[0], r[1], '|', r[2], '|', r[5], '|', r[4])
