# -*- coding: utf-8 -*-
"""Katalogdaki kopya urun kayitlarini kademeli tespit eder.
Kural: fark eden her kelime incelenir. Icerik tasiyan fark varsa AYRI URUNDUR."""
import sys, json, csv, io, re, difflib
from collections import defaultdict
sys.path.insert(0, 'analiz')
from ortak import *

cat = load_catalog()
by_id = {p['id']: p for p in cat}

# parantez ici "meta" not: urunu degistirmez, atilabilir
META_PAREN = re.compile(
    r'^\s*(discontinued|old formula|new formula|eski formul|yeni formul|renewal|renewed|'
    r'\d{4}( renewal| yenileme)?|uk|us|eu|tr|kr|korean|uk version|us version|korean version|'
    r'repack|updated|guncel|yenilenmis|version|versiyon|v\d+)\s*$', re.I)

# fark ederse AYRI urundur - varyant belirleyiciler
VARYANT = {
    'light','golden','rich','extra','mild','strong','body','cover','plus','pad','black','white',
    'eye','goz','unifiant','moisturiser','moisturizer','sheer','intense','deep','dry','oily','sensitive',
    'night','day','gece','gunduz','advanced','forte','max','pro','fresh','moist','moisture','ultra',
    'invisible','tinted','matte','glow','clear','pure','soft','hard','cool','warm','kuru','yagli',
    'karma','hassas','normal','combination','aqua','fluid','mineral','sport','kids','cocuk','baby',
    'bebek','men','erkek','women','kadin','anti','free','alcohol','no','mini','travel','kit','set',
}


def parcala(name, brand):
    """Adi: (meta-parantezsiz govde, icerik-parantezleri) olarak ayirir."""
    icerik_paren = []

    def _sub(m):
        ic = m.group(0)[1:-1]
        if META_PAREN.match(ic):
            return ' '
        icerik_paren.append(fold(ic).strip())
        return ' '

    govde = re.sub(r'\([^)]*\)', _sub, name)
    return govde, icerik_paren


for p in cat:
    govde, ic = parcala(p['name'], p['brand'])
    p['_govde'] = govde
    p['_ic'] = frozenset(ic)
    p['_clean'] = clean_name(govde, p['brand'])
    p['_keys'] = keyset(govde, p['brand'])
    p['_nums'] = frozenset(re.findall(r'\d+[.,]?\d*', p['_clean']))
    p['_pct'] = pcts(p['name'])
    p['_spf'] = spf(fold(p['name']))
    p['_types'] = types_of(govde)
    p['_dist'] = distinct_of(p['name'])
    p['_kA'] = (fold(p['brand']), clean_name(p['name'], p['brand'], drop_paren=False, drop_size=False))


def blokaj(a, b):
    """Kopya OLAMAYACAGINI gosteren sinyal. Bos donerse kopya olabilir."""
    if a['_pct'] != b['_pct']:
        return 'yuzde farkli'
    if a['_spf'] != b['_spf']:
        return 'SPF farkli'
    if a['_dist'] != b['_dist']:
        return 'kit/set/mini farkli'
    if a['_nums'] != b['_nums']:
        return 'sayi farkli (guc / seri no)'
    ta, tb = a['_types'], b['_types']
    if ta and tb and not (ta & tb):
        return 'urun tipi farkli'
    for t in (a['_keys'] ^ b['_keys']):
        if t in VARYANT:
            return 'varyant kelimesi farkli: ' + t
    # parantez ici de urunu ayirabilir: (Dry Skin) vs (Oily Combination Skin)
    for ic in (a['_ic'] ^ b['_ic']):
        for t in ic.split():
            if t in VARYANT:
                return 'parantez ici varyant farkli: ' + ic
    return ''


def typo_mu(fark, a, b):
    """Fark eden kelimeler karsi tarafta yazim hatasi olarak var mi?"""
    for t in fark:
        if t in NOISE:
            continue
        oteki = b['_keys'] if t in a['_keys'] else a['_keys']
        if not any(difflib.SequenceMatcher(None, t, o).ratio() >= 0.82 for o in oteki):
            return False
    return True


gruplar, atanmis = [], set()


def ekle(k, uyeler, neden):
    ids = tuple(sorted(u['id'] for u in uyeler))
    gruplar.append({'kademe': k, 'ids': ids, 'neden': neden})
    atanmis.update(ids)


# ---------- A: birebir ayni ----------
g = defaultdict(list)
for p in cat:
    g[p['_kA']].append(p)
for _, v in g.items():
    if len(v) > 1:
        ekle('A', v, 'ad birebir ayni (noktalama / bosluk / buyuk-kucuk farki)')

# ---------- B: meta-not, marka oneki, boyut, sus kelime farki ----------
g = defaultdict(list)
for p in cat:
    if p['id'] not in atanmis:
        g[(fold(p['brand']), p['_keys'], p['_ic'])].append(p)
for _, v in g.items():
    if len(v) > 1 and not any(blokaj(v[i], v[i + 1]) for i in range(len(v) - 1)):
        ekle('B', v, 'ayni urun; fark yalnizca marka oneki / boyut / "(Discontinued)" gibi not')

# ---------- C: yazim hatasi veya icerik-parantezi farki ----------
kalan = defaultdict(list)
for p in cat:
    if p['id'] not in atanmis:
        kalan[fold(p['brand'])].append(p)

birlik = {}


def bul(x):
    while birlik.get(x, x) != x:
        x = birlik[x]
    return x


nedenler = {}
for _, urunler in kalan.items():
    for i in range(len(urunler)):
        for j in range(i + 1, len(urunler)):
            a, b = urunler[i], urunler[j]
            if blokaj(a, b):
                continue
            fark = a['_keys'] ^ b['_keys']
            n = None
            if not fark and a['_ic'] != b['_ic']:
                n = 'parantez notu farkli: ' + (' / '.join(sorted(a['_ic'] | b['_ic'])) or '-')
            elif fark and typo_mu(fark, a, b):
                n = 'yazim hatasi: ' + ' / '.join(sorted(fark))
            if n:
                ra, rb = bul(a['id']), bul(b['id'])
                if ra != rb:
                    birlik[rb] = ra
                nedenler[bul(a['id'])] = n

ilgili = set(birlik) | {bul(x) for x in birlik}
kum = defaultdict(list)
for p in cat:
    if p['id'] in ilgili and p['id'] not in atanmis:
        kum[bul(p['id'])].append(p)
for r, v in kum.items():
    if len(v) > 1:
        ekle('C', v, nedenler.get(r, 'yakin yazim'))

# ---------- bilgi amacli: benzer ama AYRI oldugu dogrulananlar ----------
ayrimlar = defaultdict(list)
for _, urunler in kalan.items():
    for i in range(len(urunler)):
        for j in range(i + 1, len(urunler)):
            a, b = urunler[i], urunler[j]
            if a['id'] in atanmis or b['id'] in atanmis:
                continue
            bl = blokaj(a, b)
            if bl and jaccard(a['_keys'], b['_keys']) >= 0.6:
                ayrimlar[bl.split(':')[0]].append((a['name'], b['name']))

# ---------- rapor ----------
say, fazla = defaultdict(int), defaultdict(int)
for x in gruplar:
    say[x['kademe']] += 1
    fazla[x['kademe']] += len(x['ids']) - 1

print('KATALOG: %d kayit\n' % len(cat))
for k, ad in [('A', 'KESIN      '), ('B', 'COK OLASI  '), ('C', 'INCELENMELI')]:
    print('  Kademe %s %s : %3d grup, %3d fazladan kayit' % (k, ad, say[k], fazla[k]))
print('  %-24s: %3d grup, %3d fazladan kayit' % ('TOPLAM', sum(say.values()), sum(fazla.values())))
print('  Kopyalar temizlenirse essiz urun: %d\n' % (len(cat) - sum(fazla.values())))
print('  Benzer gorunup AYRI oldugu dogrulanan ciftler (kopya SAYILMADI):')
for k, v in sorted(ayrimlar.items(), key=lambda kv: -len(kv[1])):
    print('    %4d  %s' % (len(v), k))

out = [{'kademe': x['kademe'], 'neden': x['neden'], 'marka': by_id[x['ids'][0]]['brand'],
        'urunler': [{'id': i, 'ad': by_id[i]['name'], 'foto': by_id[i]['imageURL']} for i in x['ids']]}
       for x in sorted(gruplar, key=lambda x: (x['kademe'], by_id[x['ids'][0]]['brand']))]
json.dump(out, open('analiz/kopyalar.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

with io.open('analiz/kopyalar.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['grup_no', 'kademe', 'marka', 'urun_adi', 'urun_id', 'onerilen_islem', 'neden'])
    for n, x in enumerate(out, 1):
        for k, u in enumerate(x['urunler']):
            w.writerow([n, x['kademe'], x['marka'], u['ad'], u['id'],
                        'TUT' if k == 0 else 'BIRLESTIR/SIL', x['neden']])
print('\n-> analiz/kopyalar.csv + kopyalar.json')
