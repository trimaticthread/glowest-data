# -*- coding: utf-8 -*-
"""Varyant kavramlarini uc katmana ayirir.

Onceki yamada tek bir "varyant" kumesi vardi ve Clinique gibi genis markalarda
neredeyse her kelime "ayirt edici" cikiyordu; dogru eslesmelerin %88'i buradan
eleniyordu. Turkce magaza basliklari "kuru karma ciltler icin" gibi tanim
ekliyor - bunlar ayri urun demek degil.

  SERT   : iki yonlu zorunlu. Farkliysa kesinlikle baska urundur.
           goz, gece, gunduz, stick, sprey, vucut, cocuk, erkek, set, mini,
           yedek, ped
  YUMUSAK: yalnizca "bizde varsa kaynakta da olmali" yonunde ve yalnizca o
           kavram ayni markada gercekten ayirt ediciyse.
           hafif, zengin, yogunbakim, mat, renkli, altin, siyah, beyaz, gorunmez
  TANIM  : hic zorlanmaz, yalnizca uyusursa kucuk puan destegi.
           kuru, yagli, karma, hassas, normal
"""
import io

p = 'analiz/2_foto.py'
s = io.open(p, encoding='utf-8').read()
if 'SERT_KAVRAM' in s:
    print('zaten yamali'); raise SystemExit

s = s.replace("""VARYANT_KAVRAM = {
    'gunduz', 'gece', 'goz', 'hafif', 'zengin', 'yogunbakim', 'mat', 'renkli',
    'erkek', 'cocuk', 'hassas', 'kuru', 'yagli', 'karma', 'set', 'mini', 'yedek',
    'ped', 'stick', 'sprey', 'vucut', 'altin', 'siyah', 'beyaz', 'gorunmez',
}""",
"""SERT_KAVRAM = {
    'goz', 'gece', 'gunduz', 'stick', 'sprey', 'vucut', 'cocuk', 'erkek',
    'set', 'mini', 'yedek', 'ped',
}
YUMUSAK_KAVRAM = {
    'hafif', 'zengin', 'yogunbakim', 'mat', 'renkli', 'altin', 'siyah',
    'beyaz', 'gorunmez',
}
TANIM_KAVRAM = {'kuru', 'yagli', 'karma', 'hassas', 'normal'}
VARYANT_KAVRAM = SERT_KAVRAM | YUMUSAK_KAVRAM | TANIM_KAVRAM""")

ESKI = """def gecerli(u, s):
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

YENI = """def gecerli(u, s):
    \"\"\"Kapilar. Bos donerse eslesebilir, doluysa red sebebi.\"\"\"
    if not any(mv in s['_fold'] for mv in u['_mv']):
        return 'marka yok'
    ayirt = AYIRT_EDICI_KAVRAM.get(fold(u['brand']), set())

    # SERT kavramlar iki yonlu zorunlu
    sert_fark = (u['_var'] ^ s['_var']) & SERT_KAVRAM
    if sert_fark:
        return 'varyant farkli: ' + '/'.join(sorted(sert_fark))

    # YUMUSAK kavramlar: bizde varsa kaynakta da olmali (ayirt ediciyse)
    eksik = (u['_var'] - s['_var']) & YUMUSAK_KAVRAM & ayirt
    if eksik:
        return 'kaynakta eksik varyant: ' + '/'.join(sorted(eksik))
    # kaynakta fazla yumusak kavram: ancak ayirt ediciyse engel
    fazla = (s['_var'] - u['_var']) & YUMUSAK_KAVRAM & ayirt
    if fazla:
        return 'kaynakta fazla varyant: ' + '/'.join(sorted(fazla))

    if u['_pct'] and s['_pct'] and u['_pct'] != s['_pct']:
        return 'yuzde uyusmuyor'
    if u['_spf'] and s['_spf'] and u['_spf'] != s['_spf']:
        return 'SPF uyusmuyor'
    return ''"""
assert ESKI in s
s = s.replace(ESKI, YENI)

# TANIM kavramlari puanda kucuk destek olsun
ESKI_P = """    guc = min(1.0, len(u['_ay']) / 3.0)          # az kelime = zayif kanit"""
YENI_P = """    guc = min(1.0, len(u['_ay']) / 3.0)          # az kelime = zayif kanit
    # cilt tipi tanimi uyusuyorsa kucuk destek, celisiyorsa kucuk ceza
    tu, ts = u['_var'] & TANIM_KAVRAM, s['_var'] & TANIM_KAVRAM
    tanim = 1.06 if (tu and ts and (tu & ts)) else (0.92 if (tu and ts) else 1.0)"""
assert ESKI_P in s
s = s.replace(ESKI_P, YENI_P)
s = s.replace("    return round(kapsam * tip * ceza * (0.6 + 0.4 * guc), 4)",
              "    return round(min(1.0, kapsam * tip * ceza * tanim * (0.6 + 0.4 * guc)), 4)")

# ayirt edici kavram hesabi: yalnizca YUMUSAK kavramlar icin anlamli
s = s.replace("""        AYIRT_EDICI_KAVRAM[marka] = {
            c for c, n in sayac.items() if 0 < n < len(kumeler)}""",
"""        AYIRT_EDICI_KAVRAM[marka] = {
            c for c, n in sayac.items()
            if 0 < n < len(kumeler) and c in YUMUSAK_KAVRAM}""")

io.open(p, 'w', encoding='utf-8').write(s)
print('uc katmanli kavram sistemi uygulandi')
