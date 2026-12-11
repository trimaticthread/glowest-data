# -*- coding: utf-8 -*-
"""Veri seti 2026-11 imla turu: ajanların önerdiği yazım düzeltmelerini kayıtlara uygular.

    python analiz/103_imla_uygula.py _tmp/imla/duzeltme1.json [...]          (yalnız rapor)
    python analiz/103_imla_uygula.py _tmp/imla/duzeltme1.json [...] yaz      (100_kaydet ile --guncelle yazar)
Dosya: [{"kimlik", "alan", "eski", "yeni"}]. Yalnız iddialar/kullanim/uyarilar/alt_tur alanları; "eski" kayıttaki
metinle birebir aynı değilse düzeltme atlanır (arada başkası değiştirmiş olabilir). Eski sürüm kayit/_eski/'de kalır.
"""
import os, io, sys, json, importlib.util

D = r'C:/Users/Trimatic/Desktop/GlowGuide_Rapor/veri-seti-2026-11'
sp = importlib.util.spec_from_file_location('k', os.path.join(os.path.dirname(os.path.abspath(__file__)), '100_kaydet.py'))
K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
ALAN = {'iddialar', 'kullanim', 'uyarilar', 'alt_tur'}


def main(yollar, yaz):
    duz = {}
    for y in yollar:
        for d in json.load(io.open(y, encoding='utf-8-sig')):
            duz.setdefault(d['kimlik'], []).append(d)
    tamam = atla = 0
    for kim, ds in sorted(duz.items()):
        p = os.path.join(D, 'kayit', 'urun', K.GUV(kim) + '.json')
        k = json.load(io.open(p, encoding='utf-8'))
        alanlar = []
        for d in ds:
            if d['alan'] not in ALAN or k[d['alan']] != d['eski'] or not d['yeni'].strip():
                atla += 1; print('ATLA', kim, d['alan']); continue
            if d['yeni'] != d['eski']:
                k[d['alan']] = d['yeni']; alanlar.append(d['alan'])
        if alanlar:
            tamam += len(alanlar)
            if yaz:
                k['not'] = (k['not'] + ' | ' if k['not'] else '') + 'İmla turu 31.10: ' + ', '.join(sorted(set(alanlar))) + ' yazımı düzeltildi.'
                print(K.yaz('urun', k, True))
    print('duzeltilen alan', tamam, '| atlanan', atla, '| yazildi' if yaz else '| (rapor)')


if __name__ == '__main__':
    a = sys.argv[1:]
    main([x for x in a if x != 'yaz'], 'yaz' in a)
