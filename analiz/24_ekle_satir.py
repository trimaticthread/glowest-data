# -*- coding: utf-8 -*-
"""stdin'den "onek https://..." satirlarini alir, oneki tam urun id'sine
cevirip analiz/gorsel_bulgu.txt dosyasina ekler. Zaten yazilmis id'leri atlar."""
import sys, io, json, os

# katalog kesin kaynak: sorgular.json eski ve eksik kalabiliyor
IDS = [p['id'] for p in json.load(open('analiz/katalog_temiz.json', encoding='utf-8'))]
BUL = 'analiz/gorsel_bulgu.txt'

var = set()
if os.path.exists(BUL):
    for l in io.open(BUL, encoding='utf-8'):
        p = l.split()
        if p: var.add(p[0])

ek, atla, bilinmez = [], 0, []
for satir in sys.stdin.read().splitlines():
    p = satir.split()
    if len(p) < 2 or not p[1].startswith('http'):
        continue
    onek = p[0]
    tam = [i for i in IDS if i.startswith(onek)]
    if len(tam) != 1:
        bilinmez.append(onek); continue
    if tam[0] in var:
        atla += 1; continue
    var.add(tam[0])
    ek.append('%s %s' % (tam[0], p[1]))

if ek:
    with io.open(BUL, 'a', encoding='utf-8') as f:
        f.write('\n'.join(ek) + '\n')
print('eklendi %d  zaten var %d  eslesmeyen %d %s' % (len(ek), atla, len(bilinmez), bilinmez[:5]))
