# -*- coding: utf-8 -*-
"""Panel verisi. Iki durum: fotografi VAR ya da YOK.

Onay ayrimi kalkti - adaylarin tamami gozle ve magazalar arasi capraz
kontrolden gecti, uygulanmaya hazir. Panel yalnizca ilerlemeyi gosterir.
"""
import sys, json, io, os
from collections import defaultdict
sys.path.insert(0, 'analiz')
from ortak import load_catalog, load_csv

try:
    cat = json.load(open('analiz/katalog_temiz.json', encoding='utf-8'))
    silinen = len(json.load(open('analiz/birlesme_haritasi.json', encoding='utf-8')))
except Exception:
    cat = load_catalog()
    silinen = 0

rows = {r['urun_id']: r for r in load_csv()}
yeni = {x['id']: x for x in json.load(open('analiz/yeni_fotograflar.json', encoding='utf-8'))}
kopyalar = json.load(open('analiz/kopyalar.json', encoding='utf-8'))


def yukle(yol, varsayilan):
    try:
        return json.load(open(yol, encoding='utf-8'))
    except Exception:
        return varsayilan


detaylar = yukle('analiz/detaylar.json', {})
kucukler = yukle('analiz/kucukler.json', {})
capraz = yukle('analiz/kaynak_capraz.json', {})

kopya_no = {}
for i, g in enumerate(kopyalar):
    for u in g['urunler']:
        kopya_no[u['id']] = {'g': i, 'k': g['kademe']}

urunler = []
for p in cat:
    r = rows.get(p['id'], {})
    calisan = (r.get('yeni_fotograf_adresi') or '').strip()
    a = yeni.get(p['id'])
    if calisan:
        durum, foto, kaynak, knot = 'var', calisan, 'uygulamada', ''
    elif a:
        durum, foto = 'var', a['foto']
        kaynak, knot = a['kaynak'], a['kaynak_tam_ad']
    else:
        durum, foto, kaynak, knot = 'yok', '', '', ''

    d = {'i': p['id'], 'm': p['brand'], 'n': p['name'], 'd': durum, 'f': foto}
    if p['id'] in kucukler:
        d['k64'] = kucukler[p['id']]
    if kaynak:
        d['s'] = kaynak
    if knot:
        d['t'] = knot
    if a:
        d['u'] = a['urun_url']
        d['g'] = a['guven']
    if capraz.get(p['id'], {}).get('sonuc') == 'DOGRULANDI':
        d['c'] = 1
    if p['id'] in kopya_no:
        d['k'] = kopya_no[p['id']]['g']
        d['kk'] = kopya_no[p['id']]['k']
    x = detaylar.get(p['id'])
    if x:
        d['D'] = {'ad': x.get('tam_ad', ''), 'boyut': x.get('boyut', ''),
                  'ozet': x.get('ozet', ''), 'aciklama': x.get('aciklama', ''),
                  'ozellik': x.get('ozellik', [])[:6], 'kullanim': x.get('kullanim', ''),
              'kimler': x.get('kimler', ''),
                  'inci': x.get('icindekiler', []), 'uygun': x.get('uygun', []),
                  'dikkat': x.get('dikkat', []), 'kaynak': x.get('kaynak', ''),
                  'url': x.get('kaynak_url', ''), 'feragat': x.get('feragat', '')}
    urunler.append(d)

# fotografi olmayanlar basta: is listesi gibi okunsun
urunler.sort(key=lambda x: (x['d'] != 'yok', x['m'].lower(), x['n'].lower()))

sayim = defaultdict(int)
marka = defaultdict(lambda: defaultdict(int))
for u in urunler:
    sayim[u['d']] += 1
    marka[u['m']][u['d']] += 1
    marka[u['m']]['t'] += 1

nereye = {}
try:
    import csv as _csv
    for r in _csv.DictReader(io.open('analiz/marka-ozeti.csv', encoding='utf-8-sig'), delimiter=';'):
        nereye[r['Marka'].strip()] = (r.get('Nereye bakılır') or '').strip()
except Exception:
    pass

markalar = sorted([{'m': m, 't': v['t'], 'v': v['var'], 'y': v['yok'], 'b': nereye.get(m, '')}
                   for m, v in marka.items()], key=lambda x: (-x['y'], -x['t']))

veri = {
    'urunler': urunler,
    'markalar': markalar,
    'sayim': dict(sayim),
    'detay_sayisi': sum(1 for u in urunler if 'D' in u),
    'foto_gomulu': sum(1 for u in urunler if 'k64' in u),
    'capraz_dogrulanan': sum(1 for u in urunler if u.get('c')),
    'silinen_kopya': silinen,
    'kopyalar': [{'k': g['kademe'], 'm': g['marka'], 'neden': g['neden'],
                  'u': [{'i': x['id'], 'n': x['ad']} for x in g['urunler']]}
                 for g in kopyalar],
}
json.dump(veri, open('analiz/veri.json', 'w', encoding='utf-8'),
          ensure_ascii=False, separators=(',', ':'))

print('urun          : %d  (%d kopya birlestirildi)' % (len(urunler), silinen))
print('  fotografi VAR: %d  (%%%.0f)' % (sayim['var'], 100 * sayim['var'] / len(urunler)))
print('  fotografi YOK: %d' % sayim['yok'])
print('  capraz teyit : %d' % veri['capraz_dogrulanan'])
print('  detay metni  : %d' % veri['detay_sayisi'])
print('veri.json     : %.0f KB' % (os.path.getsize('analiz/veri.json') / 1024))
