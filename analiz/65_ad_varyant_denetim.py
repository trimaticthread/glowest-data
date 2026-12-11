# -*- coding: utf-8 -*-
"""Teslim edilen her fotografta uygulamadaki ad ile raftaki (fotografin geldigi) adi varyant bakimindan karsilastirir.

    python analiz/65_ad_varyant_denetim.py   -> analiz/guncel/_ad_varyant_denetim.csv

Supheli sayilanlar:
  SAYI      iki adda farkli sayilar (SPF 15 / 30, %2 / %5, 72H / 100H ...)
  VARYANT   bir adda olup digerinde olmayan ayirt edici kelime (emulsion / squalane, rich, light, night, eye, body ...)
Raftaki ad Turkce olabilecegi icin VARYANT yalniz Ingilizce ayirt edici kelimelerde ve iki ad da Ingilizceyse bakilir.
"""
import io, csv, re, glob, os, unicodedata

AYIRT = set('''emulsion squalane serum cream creme lotion toner tonic mask pad pads gel jelly balm oil foam cleanser wash
mist spray stick essence ampoule fluid milk water powder scrub peel patch eye eyes lip lips body hand night day rich light
tinted matte mineral sensitive oily dry intense intensive extra mild sun spf booster concentrate cartridge refill'''.split())
# re.I kullanilmaz: 'İ' buyuk/kucuk harf duyarsizken duz 'i' ile eslesiyor
TR = re.compile(r'[çğışöüÇĞİŞÖÜ]|\b(ve|için|krem|kremi|temizleyici|serumu|güneş|nemlendirici|yüz|tonik|bakım)\b')


def sade(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9.%+ ]+', ' ', s)


def sayilar(s):
    s = sade(s)
    s = re.sub(r'\b\d+(\.\d+)?\s*(ml|g|gr|oz|fl|adet|pcs|pads?|sheets?|ea|x)\b', ' ', s)   # boy / adet farki sayilmaz
    s = re.sub(r'\b(19|20)\d\d\b', ' ', s)                                                  # yil
    s = re.sub(r'\d+/\d+/\d+', ' ', s)
    return set(re.findall(r'\d+(?:\.\d+)?', s))


def kelime(s):
    return set(w.rstrip('s') if w.endswith('s') and w.rstrip('s') in AYIRT else w for w in sade(s).split()) & AYIRT


out = []
for f in sorted(glob.glob('guncel-fotograflar/*/_liste.csv')):
    m = os.path.basename(os.path.dirname(f))
    for r in csv.DictReader(io.open(f, encoding='utf-8-sig')):
        a, b = r['Uygulamadaki ad'], r['Raftaki adi (Turkiye)']
        if not b:
            continue
        sa, sb = sayilar(a), sayilar(b)
        if sa and sb and sa != sb:
            out.append([m, r['Urun kimligi'], a, b, 'SAYI', '%s / %s' % (' '.join(sorted(sa)), ' '.join(sorted(sb)))])
        if not TR.search(b) and not TR.search(a):
            ka, kb = kelime(a), kelime(b)
            fark = (ka - kb) | (kb - ka)
            fark -= {'cream', 'creme', 'serum', 'sun', 'spf', 'gel', 'water', 'fluid'} if (ka & kb) else set()
            if fark and ka and kb:
                out.append([m, r['Urun kimligi'], a, b, 'VARYANT', ' '.join(sorted(fark))])
with io.open('analiz/guncel/_ad_varyant_denetim.csv', 'w', encoding='utf-8-sig', newline='') as fo:
    w = csv.writer(fo)
    w.writerow(['marka', 'urun_id', 'uygulamadaki_ad', 'raftaki_ad', 'tur', 'fark'])
    w.writerows(out)
print(len(out))
for o in out:
    print(o[4], '|', o[0], '|', o[2][:70], '||', o[3][:80], '||', o[5])
