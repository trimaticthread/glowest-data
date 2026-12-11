# -*- coding: utf-8 -*-
"""Kopya kayitlari asil kayitla birlestirir: kopyaya grubun en kaliteli teslim fotografi verilir.

    python analiz/71_kopya_birlestir.py
Grup = asil kayit + ona baglanan kopyalar. Grupta teslim edilmis fotograflardan en buyuk cozunurluklu
(esitse dosyasi en buyuk) olan secilir, yd_temiz/'e alt cizgili adla kopyalanir ve kopya kayit icin
secim dosyasina F satiri (46 markasi) ya da _secim.csv satiri (csv markasi) yazilir. Ardindan 46 / 38 calistirilir.
Asil kaydin fotografi henuz yoksa kopya bekler. Adi degistigi yazan kopyalar ad_degisti.json'a da eklenir.
Cikti: analiz/guncel/_kopya_birlesme.csv (kopya, asil, secilen fotograf)
"""
import io, csv, glob, os, re, json, shutil, subprocess, sys
from PIL import Image

U = {r['urun_id']: r for r in csv.DictReader(io.open('urunler.csv', encoding='utf-8-sig'))}
T = {}
for f in glob.glob('guncel-fotograflar/*/_liste.csv'):
    for r in csv.DictReader(io.open(f, encoding='utf-8-sig')):
        T[r['Urun kimligi']] = (os.path.join(os.path.dirname(f), r['Dosya']), r)
B = [r for r in csv.DictReader(io.open('analiz/guncel/_bekleyen_ana.csv', encoding='utf-8-sig')) if r['kategori'] == 'kopya']
SUP = re.compile(r'emin değil|olabilir|\bmü\b|\bmı\b|\?|kesin değil', re.I)
ELLE = {'oACqF9': 'GH41gD'}   # nedeninde asil kimligi yazmayanlar


def bul6(s6, marka):
    c = [i for i in U if i.startswith(s6) and U[i]['marka'] == marka]
    return c[0] if len(c) == 1 else None


NOT = {}   # 46 secim dosyalarindaki [kopya] notlari (orn. "Eski adı (...)"); satir silinmeden once okunur
for f in glob.glob('analiz/guncel/esleme/*_secim.txt'):
    bol = None
    for l in io.open(f, encoding='utf-8'):
        l = l.strip()
        if l.startswith('['):
            bol = l
        elif bol == '[kopya]' and l.count(' ') >= 2:
            NOT[l.split(' ', 1)[0]] = l.split(' ', 2)[2]

ASIL = {}
for r in B:
    k, m = r['urun_id'], r['marka']
    if SUP.search(r['neden']):
        continue
    a = None
    x = re.search(r'\(([A-Za-z0-9]{20})\)', r['neden'])
    if x and x.group(1) in U:
        a = x.group(1)
    else:
        x = re.search(r'\(([A-Za-z0-9]{6})[,)]', r['neden'])
        if x:
            a = bul6(x.group(1), m)
    if not a and k[:6] in ELLE:
        a = bul6(ELLE[k[:6]], m)
    if a and a != k:
        ASIL[k] = (a, r['neden'])


def kok(k):
    g = set()
    while k in ASIL and k not in g:
        g.add(k)
        k = ASIL[k][0]
    return k


GRUP = {}
for k in ASIL:
    GRUP.setdefault(kok(k), set()).update({k, kok(k)})


def kalite(i):
    with Image.open(T[i][0]) as im:
        return (im.width * im.height, os.path.getsize(T[i][0]))


AD = 'analiz/guncel/ai_mod/ad_degisti.json'
adk = json.load(open(AD, encoding='utf-8'))
txt_mark, csv_mark, rapor = set(), set(), []
for kk, uyeler in GRUP.items():
    adaylar = [i for i in uyeler if i in T]
    if not adaylar:
        continue
    en = max(adaylar, key=kalite)
    src, r = T[en]
    for k in sorted(uyeler - set(adaylar)):
        marka = U[k]['marka']
        hedef = 'analiz/guncel/yd_temiz/kopya_%s.jpg' % re.sub(r'\W+', '_', marka + ' ' + U[k]['urun_adi']).strip('_')
        shutil.copyfile(src, hedef)
        not_ = 'Kopya kayıt; asıl kayıtla aynı fotoğraf (asıl kayıt: %s)' % U[en]['urun_adi']
        txt = 'analiz/guncel/esleme/%s_secim.txt' % re.sub(r'[^A-Za-z]', '', marka)
        if os.path.exists(txt):
            L = io.open(txt, encoding='utf-8').read().split('\n')
            L = [l for l in L if not l.startswith(k[:6] + ' ')]
            L.insert(L.index('[sec]') + 1, '%s F%s@%s 0 [%s] %s || %s' % (k[:6], hedef, r['Urun sayfasi'], r['Fotograf kaynagi'],
                                                                         r['Raftaki adi (Turkiye)'], not_))
            io.open(txt, 'w', encoding='utf-8').write('\n'.join(L))
            txt_mark.add((marka, txt))
        else:
            sad = re.sub(r'[\/:*?"<>|_]+', '-', marka).rstrip('.')
            p = 'analiz/guncel/%s_secim.csv' % sad
            R = list(csv.reader(io.open(p, encoding='utf-8-sig')))
            R = [x for x in R if x[0] != k] + [[k, U[k]['urun_adi'], r['Raftaki adi (Turkiye)'], r['Fotograf kaynagi'], hedef,
                                                r['Urun sayfasi'], not_]]
            csv.writer(io.open(p, 'w', encoding='utf-8-sig', newline='')).writerows(R)
            b = 'guncel-fotograflar/%s/_bekleyenler.csv' % sad
            Bk = [x for x in csv.reader(io.open(b, encoding='utf-8-sig')) if len(x) < 2 or x[1] != k]
            csv.writer(io.open(b, 'w', encoding='utf-8-sig', newline='')).writerows(Bk)
            csv_mark.add(p)
        neden = ASIL.get(k, ('', ''))[1] + ' ' + NOT.get(k[:6], '')
        if re.search(r'eski ad|adı değişti|yeni adı|ile değişti', neden, re.I) and k not in adk:
            adk[k] = {'eski_ad': U[k]['urun_adi'], 'yeni_ad': U[en]['urun_adi'], 'yeni_kayit': en,
                      'kaynak': 'Kopya kayıt birleştirme (yeni adlı kaydın fotoğrafı)'}
        rapor.append([U[k]['marka'], k, U[k]['urun_adi'], en, U[en]['urun_adi'], src, len(adaylar)])
json.dump(adk, open(AD, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
kb = 'analiz/guncel/kutu_bekle.json'
K = json.load(open(kb, encoding='utf-8'))
for x in rapor:
    K.pop(x[1], None)
json.dump(K, open(kb, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
with io.open('analiz/guncel/_kopya_birlesme.csv', 'w', encoding='utf-8-sig', newline='') as fo:
    w = csv.writer(fo)
    w.writerow(['marka', 'kopya_id', 'kopya_ad', 'secilen_id', 'secilen_ad', 'foto', 'aday_sayisi'])
    w.writerows(sorted(rapor))
print('birlesen', len(rapor), '| 46 markasi', len(txt_mark), '| csv markasi', len(csv_mark))
for marka, txt in sorted(txt_mark):
    subprocess.run([sys.executable, 'analiz/46_kore_secim.py', marka, txt], check=True)
for p in sorted(csv_mark):
    subprocess.run([sys.executable, 'analiz/38_teslim.py', p], check=True)
