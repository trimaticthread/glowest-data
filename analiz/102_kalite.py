# -*- coding: utf-8 -*-
"""Veri seti 2026-11 son kalite turu: INCI'deki mekanik yazım bozukluklarını düzeltir, şüphelileri listeler.

    python analiz/102_kalite.py          (yalnız rapor: neler düzeltilecek)
    python analiz/102_kalite.py yaz      (düzeltmeleri 100_kaydet ile --guncelle yazar; eski sürüm kayit/_eski/'de)
Düzeltilenler (kelime değişmez, yalnız ayırıcı/karakter): "1, 2-Hexanediol" -> "1,2-Hexanediol";
INCI'de Türkçe noktasız ı/İ -> i/I (ör. Glycerın); çift virgül/boşluk. Her düzeltme kaydın not'una eklenir.
Şüpheliler (elle bakılır, düzeltilmez): çok kısa liste, virgülsüz bitişik ad (AquaGlycerin), Türkçe çeviri ad.
"""
import os, io, re, sys, glob, json, importlib.util

D = r'C:/Users/Trimatic/Desktop/GlowGuide_Rapor/veri-seti-2026-11'
sp = importlib.util.spec_from_file_location('k', os.path.join(os.path.dirname(os.path.abspath(__file__)), '100_kaydet.py'))
K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)

SAYI = re.compile(r'(?<![\w])(\d), (\d)(?=-)')
BITISIK = re.compile(r'[a-z][A-Z][a-z]{2,}')                  # AquaGlycerin
TURKCE = re.compile(r'\b(Su|Gliserin|Parfüm|Yağı|Özü|Ekstrakt)\b')


def duzelt(inci):
    yeni, neden = inci, []
    t = SAYI.sub(r'\1,\2', yeni)
    if t != yeni: neden.append('bölünmüş sayılı ad birleştirildi (1, 2- -> 1,2-)'); yeni = t
    if re.search('[ıİ]', yeni) and not TURKCE.search(yeni):
        yeni = yeni.replace('ı', 'i').replace('İ', 'I'); neden.append('noktasız ı/İ -> i/I')
    t = re.sub(r'\s*,\s*,\s*', ', ', re.sub(r'[ \t]{2,}', ' ', yeni)).strip(' ,')
    if t != yeni: neden.append('çift virgül/boşluk temizlendi'); yeni = t
    return yeni, neden


def main(yaz):
    duz, sup = [], []
    for p in sorted(glob.glob(os.path.join(D, 'kayit', 'urun', '*.json'))):
        k = json.load(io.open(p, encoding='utf-8'))
        inci = k['inci']
        if not inci or inci == 'BULUNAMADI': continue
        yeni, neden = duzelt(inci)
        if neden:
            duz.append((k['kimlik'], k['marka'], '; '.join(neden)))
            if yaz:
                k['inci'] = yeni
                k['not'] = (k['not'] + ' | ' if k['not'] else '') + 'Kalite turu: ' + '; '.join(neden) + '.'
                print(K.yaz('urun', k, True))
        n = len([x for x in yeni.split(',') if x.strip()])
        s = []
        if n < 8 and k['kategori'] not in ('other',): s.append('kısa liste (%d madde)' % n)
        if BITISIK.search(yeni): s.append('virgülsüz bitişik ad olabilir: ' + BITISIK.search(yeni).group())
        if TURKCE.search(yeni): s.append('Türkçe çeviri ad')
        if s: sup.append((k['kimlik'], k['marka'], '; '.join(s)))
    io.open(os.path.join(D, '_tmp', 'kalite_supheli.json'), 'w', encoding='utf-8').write(json.dumps(sup, ensure_ascii=False, indent=1))
    print('duzeltilecek' if not yaz else 'duzeltilen', len(duz), '| supheli', len(sup))
    for x in duz[:40]: print('  D', *x)
    for x in sup[:60]: print('  S', *x)


if __name__ == '__main__':
    main(sys.argv[1:] == ['yaz'])
