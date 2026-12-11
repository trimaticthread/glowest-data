# -*- coding: utf-8 -*-
"""Veri seti 2026-11, düzeltme turu 2 (01.11.2026): ajan sonuçlarını birleştirir.

    python analiz/104_duzeltme2.py          (yalnız özet)
    python analiz/104_duzeltme2.py yaz      (duzeltmeler-2.csv + urunler-v2.csv yazar, mac-aktarma'ya kopyalar)
Girdi: _tmp/d2/<ajan>/sonuc.json. Var olan dosyalara (kayit/, urunler.csv) dokunmaz; yalnız yeni dosya yazar.
"""
import os, io, sys, csv, json, glob, shutil, collections

D = r'C:/Users/Trimatic/Desktop/GlowGuide_Rapor/veri-seti-2026-11'
MAC = r'C:/Users/Trimatic/Desktop/mac-aktarma'
TARIH = '2026-11-01'
ALAN = {'guncel_ad', 'inci', 'inci_url', 'ana_icerikler', 'hacim', 'kategori', 'alt_tur', 'cilt_tipi', 'iddialar',
        'kullanim', 'uyarilar', 'fiyat_tl', 'fiyat_satici', 'fiyat_url', 'resmi_url', 'barkod', 'durum', 'karar'}
# Çapraz kontrolde uygulanmayanlar: Medik8 Crystal Retinal güce özel INCI'leri incidecoder kullanıcı yüklemeleri
# (2021-2025, birbirini tutmuyor, bazıları eski formül); markanın resmi ortak listesi kayıtta kalır.
HARIC = {(k, a) for k in ('9qqlUqxjZ0H9H9IVQkac', '3AnywdUQAfD8yC57kwQF', 'r4c7rhRYW8FXaXaP9MTS',
                          '6VHZFybdMtJMFY9dujMH', 'GOK3g3PVqZTQoZC8bejA') for a in ('inci', 'inci_url')}


def is_listesi():
    L = []
    for l in io.open(os.path.join(D, '_tmp/d2/isler_ham.txt'), encoding='utf-8'):
        if l.strip():
            k, t, a = l.rstrip('\n').split('|', 2)
            L.append((k, t, a))
    return L


def main(yaz):
    isler = is_listesi()
    sonuc = {}
    for p in sorted(glob.glob(os.path.join(D, '_tmp/d2/*/sonuc.json'))):
        for s in json.load(io.open(p, encoding='utf-8-sig')):
            sonuc[(s['kimlik'], s['is'])] = s
    rows = list(csv.DictReader(io.open(os.path.join(D, 'urunler.csv'), encoding='utf-8-sig')))
    alanlar = list(rows[0].keys())
    by = {r['kimlik']: r for r in rows}

    duz, ozet, eksik, hata = [], collections.Counter(), [], []
    for k, t, a in isler:
        s = sonuc.get((k, t))
        if not s:
            eksik.append((k, t)); ozet[(t, 'SONUC_YOK')] += 1; continue
        ozet[(t, s['durum'])] += 1
        if k not in by:
            hata.append((k, 'urunler.csv içinde yok')); continue
        for d in s.get('degisiklikler', []):
            al = d['alan']
            if al not in ALAN:
                hata.append((k, 'bilinmeyen alan ' + al)); continue
            if (k, al) in HARIC:
                ozet[('haric', al)] += 1; continue
            eski = by[k].get(al, '') if al != 'karar' else ''
            yeni = str(d['yeni'])
            if al != 'karar' and yeni == eski:
                continue
            duz.append({'kimlik': k, 'alan': al, 'eski': eski, 'yeni': yeni, 'kaynak_url': d.get('kaynak_url', ''),
                        'erisim_tarihi': TARIH, 'not': (d.get('not') or s.get('not') or '').strip()})
    print('is', len(isler), '| sonuc', len(sonuc), '| degisiklik', len(duz), '| sonucsuz', len(eksik))
    for (t, du), n in sorted(ozet.items()):
        print(f'  {t:22s} {du:12s} {n}')
    for h in hata:
        print('HATA', *h)
    if not yaz:
        return
    v2 = {k: dict(r) for k, r in by.items()}
    for d in duz:
        if d['alan'] == 'karar':
            continue
        r = v2[d['kimlik']]
        r[d['alan']] = d['yeni']
        r['erisim_tarihi'] = TARIH
        ek = f"Düzeltme turu 2 ({TARIH}): {d['alan']} güncellendi."
        if ek not in r['not']:
            r['not'] = (r['not'] + ' | ' if r['not'] else '') + ek
    F = ['kimlik', 'alan', 'eski', 'yeni', 'kaynak_url', 'erisim_tarihi', 'not']
    p1 = os.path.join(D, 'duzeltmeler-2.csv')
    with io.open(p1, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, F); w.writeheader(); w.writerows(duz)
    p2 = os.path.join(D, 'urunler-v2.csv')
    with io.open(p2, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, alanlar); w.writeheader(); w.writerows(v2[r['kimlik']] for r in rows)
    for p in (p1, p2):
        shutil.copy2(p, MAC)
    print('yazildi', p1, p2, '-> mac-aktarma')


if __name__ == '__main__':
    main('yaz' in sys.argv[1:])
