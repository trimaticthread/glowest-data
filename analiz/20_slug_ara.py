# -*- coding: utf-8 -*-
"""Bulunamayan urunler icin gevsek slug aramasi.

Ana eslestirici sert kapilar kullaniyor (tip, varyant, yuzde, SPF...). Bu iyi
ama Turkce magaza adlari Ingilizce katalog adiyla tutmadiginda dogru kayit da
eleniyor. Burada kapilar kapali: yalnizca ADIN kaynakta gecip gecmedigine
bakilir, sonuc dogrudan uygulanmaz - gozle onaya gider.

Yalnizca HIC ADAYI OLMAYAN urunler icin calisir.

    python analiz/20_slug_ara.py
Cikti: analiz/slug_adaylari.json  +  kontrol sayfalari icin veri
"""
import sys, json, re
sys.path.insert(0, 'analiz')
from ortak import (load_catalog, load_csv, fold, tokens, clean_name,
                   types_of, pcts, spf)
import importlib.util

_sp = importlib.util.spec_from_file_location('foto', 'analiz/2_foto.py')
foto = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(foto)

# bu kelimeler her uruns gecer, ayirt etmez
COK_GENEL = {
    'krem', 'cream', 'serum', 'jel', 'gel', 'losyon', 'lotion', 'yuz', 'face',
    'cilt', 'skin', 'bakim', 'care', 'ml', 'gr', 'spf', 'gunes', 'sun', 'the',
    've', 'icin', 'for', 'with', 'and', 'plus', 'yeni', 'new',
}


def anahtar(ad, marka):
    """Adin ayirt edici kelimeleri - sayilar ve kisa ekler dahil."""
    t = [x for x in tokens(clean_name(ad, marka)) if len(x) > 2 and x not in COK_GENEL]
    return [x for x in t if not x.isdigit() or len(x) >= 2]


def main():
    cat = load_catalog()
    rows = {r['urun_id']: r for r in load_csv()}
    var = {x['id'] for x in json.load(open('analiz/yeni_fotograflar.json', encoding='utf-8'))}
    try:
        red = json.load(open('analiz/red_listesi.json', encoding='utf-8'))
    except Exception:
        red = {}
    red = {k: set(v if isinstance(v, list) else [v]) for k, v in red.items()}

    foto.katman_yukle()
    kaynaklar = foto.hazirla(foto.korendy_kaynagi() + foto.gratis_kaynagi() + foto.ek_kaynaklar())
    print('kaynak: %d kayit' % len(kaynaklar))

    # marka -> kaynak dizini
    from collections import defaultdict
    dizin = defaultdict(list)
    for s in kaynaklar:
        dizin[s['kaynak']].append(s)

    hedef = [p for p in cat
             if not (rows.get(p['id'], {}).get('yeni_fotograf_adresi') or '').strip()
             and p['id'] not in var]
    print('adayi olmayan urun: %d\n' % len(hedef))

    # bir fotograf tek urune: mevcut kullanimda olanlari isaretle
    kullanilan = {x['foto'] for x in
                  json.load(open('analiz/yeni_fotograflar.json', encoding='utf-8'))}
    for r in rows.values():
        a = (r.get('yeni_fotograf_adresi') or '').strip()
        if a:
            kullanilan.add(a)

    sonuc = []
    for p in hedef:
        mv = foto.marka_varyantlari(p['brand'])
        ah = anahtar(p['name'], p['brand'])
        if len(ah) < 2:
            continue
        en_iyi = None
        for s in kaynaklar:
            if s['foto'] in kullanilan:
                continue
            if s['foto'] in red.get(p['id'], ()):
                continue
            if not any(m in s['_fold'] for m in mv):
                continue
            tut = sum(1 for t in ah if t in s['_all']
                      or any(k.startswith(t[:5]) for k in s['_all'] if len(k) >= 5))
            oran = tut / len(ah)
            if oran < 0.75:                     # adin dortte ucu gecmeli
                continue
            # kaynakta bizde olmayan cok fazla kelime varsa uzaklastir
            fazla = len([t for t in s['_ay'] if t not in ah and len(t) > 3])
            puan = oran - 0.02 * fazla + (0.06 if foto.kat(s['kaynak']) == 1 else 0)
            if not en_iyi or puan > en_iyi[0]:
                en_iyi = (puan, s)
        if en_iyi and en_iyi[0] >= 0.62:
            _, s = en_iyi
            kullanilan.add(s['foto'])
            sonuc.append({
                'id': p['id'], 'marka': p['brand'], 'ad': p['name'],
                'guven': 'SLUG', 'puan': round(en_iyi[0], 3),
                'kaynak': s['kaynak'], 'katman': foto.kat(s['kaynak']),
                'kaynak_ad': s['ad'], 'kaynak_tam_ad': s['tam_ad'],
                'foto': s['foto'], 'urun_url': s['urun_url'],
            })

    sonuc.sort(key=lambda x: (x['marka'], x['ad']))
    json.dump(sonuc, open('analiz/slug_adaylari.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)

    from collections import Counter
    print('SLUG ARAMASIYLA BULUNAN: %d urun' % len(sonuc))
    print('  markalara gore:', dict(Counter(x['marka'] for x in sonuc).most_common(10)))
    print('  kaynaklara gore:', dict(Counter(x['kaynak'] for x in sonuc).most_common(8)))
    print('\nornek:')
    for x in sonuc[:10]:
        print('  %-42s -> %s' % (x['ad'][:42], x['kaynak_tam_ad'][:52]))
    print('\n-> analiz/slug_adaylari.json  (gozle onaya gidecek)')


if __name__ == '__main__':
    main()
