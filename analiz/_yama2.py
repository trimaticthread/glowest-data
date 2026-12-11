# -*- coding: utf-8 -*-
"""2_foto.py: varyant ve tip kapilarini yonlu hale getirir.

Sorun: Turkce magaza basliklari fazladan kelime tasiyor ("yagsiz nemlendirici",
"gece kremi"). Kapi tam kume esitligi aradigi icin dogru eslesmeler de eleniyordu
(orneklemde %61 buradan dusuyordu).

Yeni kural iki yonlu degil, TEK yonlu:
  - Bizim adimizdaki her varyant kavrami kaynakta da OLMALI. (Photoderm Light
    ile Photoderm Golden birbirine karismasin diye asil kural buydu.)
  - Kaynaktaki FAZLA kavram, ancak o kavram ayni markada baska bir urunumuzu
    ayirt ediyorsa engel olur. Bioderma katalogunda "Golden" diye bir urun
    varsa "golden" ayirt edicidir; yoksa Turkce aciklama gurultusudur.

Tip kapisi da benzer: kesisim yoksa artik direkt elemek yerine, ayirt edici
kelime kapsami cok yuksekse (>=0.85) puan cezasiyla geciyor.
"""
import io

p = 'analiz/2_foto.py'
s = io.open(p, encoding='utf-8').read()
if 'AYIRT_EDICI_KAVRAM' in s:
    print('zaten yamali'); raise SystemExit

ESKI = """def gecerli(u, s):
    \"\"\"Kapilar. Bos donerse eslesebilir, doluysa red sebebi.\"\"\"
    if not any(mv in s['_fold'] for mv in u['_mv']):
        return 'marka yok'
    if u['_var'] != s['_var']:
        fark = u['_var'] ^ s['_var']
        return 'varyant farkli: ' + '/'.join(sorted(fark))
    if u['_pct'] and s['_pct'] and u['_pct'] != s['_pct']:
        return 'yuzde uyusmuyor'
    if u['_spf'] and s['_spf'] and u['_spf'] != s['_spf']:
        return 'SPF uyusmuyor'
    if u['_tip'] and s['_tip'] and not (u['_tip'] & s['_tip']):
        return 'urun tipi uyusmuyor'
    return ''"""

YENI = """# marka -> o markada urunleri birbirinden ayiran varyant kavramlari.
# Katalogdan uretilir; kaynaktaki fazla kavram ancak burada varsa engeldir.
AYIRT_EDICI_KAVRAM = {}


def ayirt_edici_kavram_kur(cat):
    from collections import defaultdict
    g = defaultdict(list)
    for p in cat:
        g[fold(p['brand'])].append(varyantlar(p['name']))
    for marka, kumeler in g.items():
        sayac = defaultdict(int)
        for k in kumeler:
            for c in k:
                sayac[c] += 1
        # kavram markanin bazi urunlerinde var, hepsinde degil -> ayirt edici
        AYIRT_EDICI_KAVRAM[marka] = {
            c for c, n in sayac.items() if 0 < n < len(kumeler)}


def gecerli(u, s):
    \"\"\"Kapilar. Bos donerse eslesebilir, doluysa red sebebi.\"\"\"
    if not any(mv in s['_fold'] for mv in u['_mv']):
        return 'marka yok'
    # bizdeki her varyant kaynakta da olmali
    eksik = u['_var'] - s['_var']
    if eksik:
        return 'kaynakta eksik varyant: ' + '/'.join(sorted(eksik))
    # kaynaktaki fazlalik, ancak ayni markada ayirt edici bir kavramsa engel
    fazla = s['_var'] - u['_var']
    if fazla & AYIRT_EDICI_KAVRAM.get(fold(u['brand']), set()):
        return 'kaynakta ayirt edici fazla varyant: ' + '/'.join(
            sorted(fazla & AYIRT_EDICI_KAVRAM.get(fold(u['brand']), set())))
    if u['_pct'] and s['_pct'] and u['_pct'] != s['_pct']:
        return 'yuzde uyusmuyor'
    if u['_spf'] and s['_spf'] and u['_spf'] != s['_spf']:
        return 'SPF uyusmuyor'
    return ''"""
assert ESKI in s
s = s.replace(ESKI, YENI)

# puan: tip uyusmazligi artik burada, ceza olarak
ESKI_P = """    tip = 1.0 if (u['_tip'] & s['_tip']) else 0.75"""
YENI_P = """    # tip kapisi yumusatildi: kesisim yoksa yalnizca cok yuksek kapsamda gecer
    if u['_tip'] and s['_tip'] and not (u['_tip'] & s['_tip']):
        if kapsam < 0.85:
            return 0.0
        tip = 0.72
    else:
        tip = 1.0 if (u['_tip'] & s['_tip']) else 0.88"""
assert ESKI_P in s
s = s.replace(ESKI_P, YENI_P)

# kurulum cagrisi
ESKI_K = """    kaynaklar = hazirla(korendy_kaynagi() + gratis_kaynagi() + ek_kaynaklar())
    idf_kur(kaynaklar)"""
YENI_K = """    ayirt_edici_kavram_kur(cat)
    kaynaklar = hazirla(korendy_kaynagi() + gratis_kaynagi() + ek_kaynaklar())
    idf_kur(kaynaklar)"""
assert ESKI_K in s
s = s.replace(ESKI_K, YENI_K)

io.open(p, 'w', encoding='utf-8').write(s)
print('yonlu varyant + yumusak tip kapisi uygulandi')
