# -*- coding: utf-8 -*-
"""Hic adayi olmayan urunler icin ZAYIF oneri katmani ekler.

Esigin altinda kalan ama kapilardan gecen en iyi kaynagi, yalnizca baska hicbir
adayi olmayan urunlere 'ZAYIF' etiketiyle verir. Bunlar otomatik uygulanmaz -
panelde insan onayindan gecer. Amac: her urunun onunde bakilacak bir sey olsun.
"""
import io

p = 'analiz/2_foto.py'
s = io.open(p, encoding='utf-8').read()
if 'ZAYIF' in s:
    print('zaten yamali'); raise SystemExit

ESKI = """    adaylar = {}
    for p in hedef:
        en = []
        for s in kaynaklar:
            if not any(mv in s['_fold'] for mv in p['_mv']):
                continue
            if gecerli(p, s):
                continue
            sk = puan(p, s)
            if sk >= ESIK:
                en.append((sk, s))
        en.sort(key=lambda x: (-x[0], x[1]['kaynak'] != 'Korendy', len(x[1]['ad'])))
        if en:
            adaylar[p['id']] = en[:5]"""

YENI = """    ZAYIF_ESIK = float(__import__('os').environ.get('GG_ZAYIF', '0.26'))
    adaylar, zayif = {}, {}
    for p in hedef:
        en, alt = [], []
        for s in kaynaklar:
            if not any(mv in s['_fold'] for mv in p['_mv']):
                continue
            if gecerli(p, s):
                continue
            sk = puan(p, s)
            if sk >= ESIK:
                en.append((sk, s))
            elif sk >= ZAYIF_ESIK:
                alt.append((sk, s))
        en.sort(key=lambda x: (-x[0], x[1]['kaynak'] != 'Korendy', len(x[1]['ad'])))
        if en:
            adaylar[p['id']] = en[:5]
        elif alt:
            alt.sort(key=lambda x: -x[0])
            zayif[p['id']] = alt[:3]
    print('  zayif oneri uretilen urun: %d' % len(zayif))"""
assert ESKI in s
s = s.replace(ESKI, YENI)

# sahiplendirme dongusune zayiflari da kat (once guclu adaylar yerlesir)
ESKI2 = """    sahip, sonuc = {}, {}
    for pid, en in sorted(adaylar.items(), key=lambda kv: -kv[1][0][0]):
        for sk, s in en:
            o = sahip.get(s['foto'])
            if o is None or kopya_grup.get(o, -1) == kopya_grup.get(pid, -2):
                sahip.setdefault(s['foto'], pid)
                sonuc[pid] = (sk, s)
                break"""
YENI2 = """    sahip, sonuc, zayif_sonuc = {}, {}, {}
    for pid, en in sorted(adaylar.items(), key=lambda kv: -kv[1][0][0]):
        for sk, s in en:
            o = sahip.get(s['foto'])
            if o is None or kopya_grup.get(o, -1) == kopya_grup.get(pid, -2):
                sahip.setdefault(s['foto'], pid)
                sonuc[pid] = (sk, s)
                break
    # zayiflar en sona: guclu adaylarin aldigi fotografi kullanamazlar
    for pid, en in sorted(zayif.items(), key=lambda kv: -kv[1][0][0]):
        for sk, s in en:
            if s['foto'] not in sahip:
                sahip[s['foto']] = pid
                zayif_sonuc[pid] = (sk, s)
                break"""
assert ESKI2 in s
s = s.replace(ESKI2, YENI2)

# ciktiya zayiflari da yaz
ESKI3 = """    for pid, (sk, s) in sonuc.items():
        p = by_id[pid]
        k = 'YUKSEK' if sk >= 0.85 else ('ORTA' if sk >= 0.68 else 'DUSUK')"""
YENI3 = """    for pid, (sk, s) in list(sonuc.items()) + list(zayif_sonuc.items()):
        p = by_id[pid]
        if pid in zayif_sonuc:
            k = 'ZAYIF'
        else:
            k = 'YUKSEK' if sk >= 0.85 else ('ORTA' if sk >= 0.68 else 'DUSUK')"""
assert ESKI3 in s
s = s.replace(ESKI3, YENI3)

s = s.replace("""    for k in ['YUKSEK', 'ORTA', 'DUSUK']:""",
              """    for k in ['YUKSEK', 'ORTA', 'DUSUK', 'ZAYIF']:""")
s = s.replace("""    print('\\nHALA KAYNAKSIZ: %d urun' % (len(hedef) - len(out)))""",
              """    print('   (ZAYIF = esik alti, yalnizca baska adayi olmayan urunlere verildi;')
    print('    otomatik uygulanmaz, panelde onay bekler)')
    print('\\nHIC ADAY CIKMAYAN: %d urun' % (len(hedef) - len(out)))""")
s = s.replace("""        if p['id'] not in sonuc:""", """        if p['id'] not in sonuc and p['id'] not in zayif_sonuc:""")

io.open(p, 'w', encoding='utf-8').write(s)
print('ZAYIF oneri katmani eklendi')
