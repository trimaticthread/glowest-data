# -*- coding: utf-8 -*-
"""Fotografi eksik urunler icin kaynaklardan aday fotograf adresi bulur.

Kaynaklar
  Korendy (Shopify)  : baslik "Marka - Ingilizce Ad (Turkce aciklama) boyut"
                       -> Ingilizce ad ayrilabiliyor, guvenilir eslesme
  Gratis (sitemap)   : slug tamamen Turkce, fotograf adresi sitemap icinde hazir
                       -> sozluk.py kopru kuruyor

Guvenlik kurallari (OKU-BENI'deki 5 kural + eklenenler)
  1 marka iki tarafta da gecmeli
  2 kit/set/trial/mini gibi ayiricilar birebir ayni olmali
  3 urun tipi tutmali (krem != tonik != serum != temizleyici != gunes)
  4 yuzde ve SPF tutmali
  5 bir fotograf tek urune - istisna: ayni kopya grubundaki urunler
  6 varyant kavramlari tutmali (gunduz/gece, goz, hafif/zengin, erkek/cocuk...)
"""
import sys, json, csv, io, re
from collections import defaultdict
sys.path.insert(0, 'analiz')
from ortak import *
from sozluk import kavram, esdeger, KAVRAM

# fark ederse AYRI urundur - kavram duzeyinde karsilastirilir
ESIK = float(__import__('os').environ.get('GG_ESIK', '0.42'))

SERT_KAVRAM = {
    'goz', 'gece', 'gunduz', 'stick', 'sprey', 'vucut', 'cocuk', 'erkek',
    'set', 'mini', 'yedek', 'ped',
}
YUMUSAK_KAVRAM = {
    'hafif', 'zengin', 'yogunbakim', 'mat', 'renkli', 'altin', 'siyah',
    'beyaz', 'gorunmez',
}
TANIM_KAVRAM = {'kuru', 'yagli', 'karma', 'hassas', 'normal'}
# vucut bolgesi: bir tarafta varsa digerinde de olmali.
# "Cold Cream Lip Balm" ile "cold cream 40 ml" ayni urun degil.
BOLGE_TIP = {'dudak', 'goz', 'sac', 'sampuan'}
# katalog cilt bakimi. Kaynak makyaj ya da parfumse o urun bizim degildir.
BIZDE_OLMAYAN_TIP = {'makyaj', 'parfum'}
VARYANT_KAVRAM = SERT_KAVRAM | YUMUSAK_KAVRAM | TANIM_KAVRAM

# tip/genel kelimeler: ayirt edici sayilmaz (tip kapisi zaten bakiyor)
GENEL = set()
for _kws in TYPES.values():
    for _kw in _kws:
        GENEL.update(_kw.split())
GENEL |= NOISE | {
    'skin', 'cilt', 'yuz', 'face', 'facial', 'bakim', 'bakimi', 'care', 'urun', 'product',
    've', 'icin', 'ile', 'acid', 'asit', 'ml', 'gr', 'g', 'paris', 'cosmetics', 'beauty',
}

MARKA_ESANLAM = {
    'la roche posay': ['la roche posay', 'la roche-posay', 'laroche', 'la-roche'],
    "l'oreal paris": ['loreal', "l'oreal", 'l oreal'],
    'estee lauder': ['estee lauder', 'estee'],
    'the ordinary': ['the ordinary', 'ordinary'],
    'beauty of joseon': ['beauty of joseon', 'joseon'],
    'dr.ceuracle': ['dr ceuracle', 'ceuracle'],
    "i'm from": ['i m from', 'im from', 'imfrom'],
    'ma:nyo': ['ma nyo', 'manyo'],
    'maru.derm': ['maru derm', 'maruderm'],
    'cream co.': ['cream co', 'creamco'],
    'vt cosmetics': ['vt cosmetics'],
    'the purest solutions': ['purest solutions', 'the purest'],
    'janssen cosmetics': ['janssen'],
    'mia klinika': ['mia klinika', 'miaklinika'],
    'she vec': ['she vec', 'shevec'],
    'yves rocher': ['yves rocher'],
}


def marka_varyantlari(marka):
    f = fold(marka)
    v = MARKA_ESANLAM.get(f, [])
    cand = [f, f.replace('.', ' '), f.replace("'", ''), f.replace(':', ' ')] + v
    return {' '.join(fold(x).split()) for x in cand if len(fold(x)) >= 3}


def ayirt_edici(name, brand):
    """Urunu tanimlayan asil kelimeler (marka + genel kelimeler cikarilmis)."""
    return {t for t in tokens(clean_name(name, brand)) if t not in GENEL and len(t) > 1}


def varyantlar(text):
    """Metindeki varyant KAVRAMLARI (dil bagimsiz)."""
    return {kavram(t) for t in tokens(fold(text))} & VARYANT_KAVRAM


def kapsandi(t, kaynak_tokens):
    """Kelime kaynakta var mi - TR/EN esdegerleri dahil, ek olarak on-ek eslesmesi."""
    if esdeger(t) & kaynak_tokens:
        return True
    if len(t) >= 6:
        return any(k.startswith(t[:6]) or t.startswith(k[:6]) for k in kaynak_tokens if len(k) >= 6)
    return False


# ----------------------------------------------------------------- kaynaklar
KORENDY_CORE = re.compile(r'^\s*(?:[^-]{1,40}\s*-\s*)?(.*?)(?:\s*\(|$)')


def korendy_kaynagi():
    out = []
    for p in load_korendy():
        if not p.get('images'):
            continue
        t = p['title']
        m = KORENDY_CORE.match(t)
        core = (m.group(1) if m else t).strip()
        core = SIZE_RE.sub(' ', core).strip(' -')
        out.append({'kaynak': 'Korendy', 'marka': p.get('vendor') or '', 'tam_ad': t, 'ad': core,
                    'foto': p['images'][0]['src'].split('?')[0],
                    'urun_url': 'https://korendy.com.tr/products/' + p['handle']})
    return out


def gratis_kaynagi():
    out = []
    for r in load_gratis():
        if not r['image']:
            continue
        out.append({'kaynak': 'Gratis', 'marka': '', 'tam_ad': r['title'], 'ad': r['title'],
                    'foto': r['image'], 'urun_url': r['url']})
    return out


def ek_kaynaklar(klasor='kaynak'):
    """kaynak/ klasorune atilan her dosya otomatik kaynak olur.
       *.xml  -> sitemap (image:loc iceren)
       *.jsonl-> Shopify products.json dokumu (her satir bir sayfa)"""
    import glob, os
    out = []
    ayar = {}
    try:
        ayar = json.load(open(os.path.join(klasor, 'kaynaklar.json'), encoding='utf-8'))
    except Exception:
        pass
    for yol in sorted(glob.glob(os.path.join(klasor, '*.xml'))):
        ad = os.path.splitext(os.path.basename(yol))[0]
        mk = (ayar.get(ad.replace('-og', '')) or {}).get('marka', '')
        try:
            for r in load_gratis(yol):
                if r['image']:
                    out.append({'kaynak': ad, 'marka': mk,
                                'tam_ad': (mk + ' ' + r['title']).strip(), 'ad': r['title'],
                                'foto': r['image'], 'urun_url': r['url']})
        except Exception as e:
            print('  ! %s okunamadi: %s' % (yol, e))
    for yol in sorted(glob.glob(os.path.join(klasor, '*.jsonl'))):
        ad = os.path.splitext(os.path.basename(yol))[0]
        try:
            for p in load_korendy(yol):
                if not p.get('images'):
                    continue
                m = KORENDY_CORE.match(p['title'])
                core = SIZE_RE.sub(' ', (m.group(1) if m else p['title'])).strip(' -')
                out.append({'kaynak': ad, 'marka': p.get('vendor') or '', 'tam_ad': p['title'],
                            'ad': core, 'foto': p['images'][0]['src'].split('?')[0],
                            'urun_url': p.get('_store', '') + '/products/' + p['handle']})
        except Exception as e:
            print('  ! %s okunamadi: %s' % (yol, e))
    if out:
        print('  + kaynak/ klasorunden %d ek kayit' % len(out))
    return out


KATMAN = {}


def katman_yukle(klasor='kaynak'):
    """1 marka sitesi, 2 kozmetik/eczane zinciri, 3 pazaryeri.
    Ayni urun icin birden fazla aday varsa dusuk katman tercih edilir."""
    import os
    try:
        d = json.load(open(os.path.join(klasor, 'kaynaklar.json'), encoding='utf-8'))
    except Exception:
        return
    for ad, v in d.items():
        if isinstance(v, dict) and 'katman' in v:
            KATMAN[ad] = v['katman']
            KATMAN[ad + '-og'] = v['katman']


def kat(kaynak):
    return KATMAN.get(kaynak, KATMAN.get(kaynak.replace('-og', ''), 2))


def olu_adresler(yol='analiz/olu_adresler.json'):
    """Acilmayan adresler + gozle bakilip reddedilen eslesmeler."""
    try:
        return set(json.load(open(yol, encoding='utf-8')))
    except Exception:
        return set()


# Gozle reddedilenler URUN BAZLI tutulur. A urunu icin yanlis olan fotograf
# B urunu icin dogru olabilir; havuzdan topyekun silmek kapsami dusuruyordu.
URUN_RED = {}


def urun_red_yukle(yol='analiz/red_listesi.json'):
    try:
        d = json.load(open(yol, encoding='utf-8'))
    except Exception:
        return
    for pid, v in d.items():
        URUN_RED[pid] = set([v] if isinstance(v, str) else v)


def vazgecilenler():
    """Iki tur ust uste gozle reddedilmis urunler - aday aranmaz."""
    try:
        return set(json.load(open('analiz/vazgecilenler.json', encoding='utf-8')))
    except Exception:
        return set()


def hazirla(kaynaklar):
    olu = olu_adresler()
    if olu:
        onc = len(kaynaklar)
        kaynaklar = [s for s in kaynaklar if s['foto'] not in olu]
        print('  - dogrulamada olu cikan %d adres havuzdan cikarildi' % (onc - len(kaynaklar)))
    for s in kaynaklar:
        f = fold(s['tam_ad'] + ' ' + s['marka'])
        s['_fold'] = ' ' + ' '.join(f.split()) + ' '
        s['_all'] = set(tokens(f))
        s['_tip'] = types_of(s['tam_ad'])
        s['_var'] = varyantlar(s['tam_ad'])
        s['_pct'] = pcts(s['tam_ad'])
        s['_spf'] = spf(f)
        s['_ay'] = ayirt_edici(s['ad'], s['marka'])
    return kaynaklar


# ------------------------------------------------------------------ eslestir
# marka -> o markada urunleri birbirinden ayiran varyant kavramlari.
# Katalogdan uretilir; kaynaktaki fazla kavram ancak burada varsa engeldir.
AYIRT_EDICI_KAVRAM = {}


# marka -> o markanin urunlerini birbirinden ayiran kelimeler.
# "Heliocare 360 Water Gel" ile "Heliocare 360 Sensation" ayri urunlerdir;
# 'water' ve 'sensation' bu markada ayirt edicidir, kaynakta da bulunmalidir.
MARKA_AYIRT_TOKEN = {}


def marka_ayirt_token_kur(cat):
    from collections import defaultdict
    g = defaultdict(list)
    for p in cat:
        g[fold(p['brand'])].append(ayirt_edici(p['name'], p['brand']))
    for marka, kumeler in g.items():
        n = len(kumeler)
        sayac = defaultdict(int)
        for k in kumeler:
            for t in k:
                sayac[t] += 1
        # en az 2 urunde gecsin (tek seferlik kelime seri adi degil),
        # ama markanin cogunda olmasin (o zaman ayirt etmez)
        MARKA_AYIRT_TOKEN[marka] = {
            t for t, c in sayac.items() if 2 <= c <= max(2, int(n * 0.6))}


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
            c for c, n in sayac.items()
            if 0 < n < len(kumeler) and c in YUMUSAK_KAVRAM}


def gecerli(u, s):
    """Kapilar. Bos donerse eslesebilir, doluysa red sebebi."""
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

    yabanci = (s['_tip'] - u['_tip']) & BIZDE_OLMAYAN_TIP
    if yabanci:
        return 'kaynak makyaj/parfum: ' + '/'.join(sorted(yabanci))
    bolge_fark = (u['_tip'] ^ s['_tip']) & BOLGE_TIP
    if bolge_fark:
        return 'vucut bolgesi farkli: ' + '/'.join(sorted(bolge_fark))
    if u['_pct'] and s['_pct'] and u['_pct'] != s['_pct']:
        return 'yuzde uyusmuyor'
    if u['_spf'] and s['_spf'] and u['_spf'] != s['_spf']:
        return 'SPF uyusmuyor'
    return ''


IDF = {}


def idf_kur(kaynaklar):
    """Kelime ne kadar nadirse o kadar belirleyici. 'pear' nadir, 'cream' sik."""
    import math
    df = defaultdict(int)
    for s in kaynaklar:
        for t in s['_all']:
            df[t] += 1
    n = len(kaynaklar)
    for t, c in df.items():
        IDF[t] = math.log(n / (1 + c))
    IDF['_varsayilan'] = math.log(n / 1.0)      # hic gecmeyen kelime = cok nadir


def agirlik(t):
    return max(0.35, min(IDF.get(t, IDF.get('_varsayilan', 6.0)), 9.0))


def puan(u, s):
    if not u['_ay']:
        return 0.0
    top = tut = 0.0
    for t in u['_ay']:
        w = agirlik(t)
        top += w
        if kapsandi(t, s['_all']):
            tut += w
    kapsam = tut / top if top else 0.0
    if kapsam < 0.5:
        return 0.0
    # en nadir kelime (icerik / seri adi) kaynakta yoksa bu urun degildir
    nadir = max(u['_ay'], key=agirlik)
    if agirlik(nadir) >= 7.0 and not kapsandi(nadir, s['_all']):
        return 0.0
    # tip kapisi yumusatildi: kesisim yoksa yalnizca cok yuksek kapsamda gecer
    if u['_tip'] and s['_tip'] and not (u['_tip'] & s['_tip']):
        if kapsam < 0.85:
            return 0.0
        tip = 0.72
    else:
        tip = 1.0 if (u['_tip'] & s['_tip']) else 0.88
    guc = min(1.0, len(u['_ay']) / 3.0)          # az kelime = zayif kanit
    # cilt tipi tanimi uyusuyorsa kucuk destek, celisiyorsa kucuk ceza
    tu, ts = u['_var'] & TANIM_KAVRAM, s['_var'] & TANIM_KAVRAM
    tanim = 1.06 if (tu and ts and (tu & ts)) else (0.92 if (tu and ts) else 1.0)
    ceza = 0.85 if (u['_pct'] and not s['_pct']) else 1.0   # bizde yuzde var, kaynakta yok
    return round(min(1.0, kapsam * tip * ceza * tanim * (0.6 + 0.4 * guc)), 4)


def main():
    cat = load_catalog()
    rows = {r['urun_id']: r for r in load_csv()}
    kopya_grup = {}
    try:
        for i, g in enumerate(json.load(open('analiz/kopyalar.json', encoding='utf-8'))):
            for x in g['urunler']:
                kopya_grup[x['id']] = i
    except FileNotFoundError:
        pass

    for p in cat:
        p['_mv'] = marka_varyantlari(p['brand'])
        p['_tip'] = types_of(p['name'])
        p['_var'] = varyantlar(p['name'])
        p['_pct'] = pcts(p['name'])
        p['_spf'] = spf(fold(p['name']))
        p['_ay'] = ayirt_edici(p['name'], p['brand'])
        r = rows.get(p['id'], {})
        p['_mevcut'] = (r.get('yeni_fotograf_adresi') or '').strip()

    katman_yukle()
    urun_red_yukle()
    ayirt_edici_kavram_kur(cat)
    marka_ayirt_token_kur(cat)
    kaynaklar = hazirla(korendy_kaynagi() + gratis_kaynagi() + ek_kaynaklar())
    idf_kur(kaynaklar)
    print('Kaynak: %d fotografli kayit (Korendy %d, Gratis %d)' % (
        len(kaynaklar), sum(1 for s in kaynaklar if s['kaynak'] == 'Korendy'),
        sum(1 for s in kaynaklar if s['kaynak'] == 'Gratis')))

    # marka on-indeksi - 1456 x 15715 taramayi kisaltir
    idx = defaultdict(list)
    for s in kaynaklar:
        idx[s['kaynak']].append(s)

    vazgec = vazgecilenler()
    hedef = [p for p in cat if not p['_mevcut'] and p['id'] not in vazgec]
    if vazgec:
        print('  - gozle iki kez elenen %d urun icin aday aranmiyor' % len(vazgec))
    print('Fotografi eksik urun: %d\n' % len(hedef))

    ZAYIF_ESIK = float(__import__('os').environ.get('GG_ZAYIF', '0.26'))
    adaylar, zayif = {}, {}
    for p in hedef:
        en, alt = [], []
        red = URUN_RED.get(p['id'], ())
        for s in kaynaklar:
            if s['foto'] in red:          # bu urun icin gozle reddedilmisti
                continue
            if not any(mv in s['_fold'] for mv in p['_mv']):
                continue
            if gecerli(p, s):
                continue
            sk = puan(p, s)
            if sk >= ESIK:
                en.append((sk, s))
            elif sk >= ZAYIF_ESIK:
                alt.append((sk, s))
        # once katman (marka sitesi > zincir > pazaryeri), sonra puan
        en.sort(key=lambda x: (kat(x[1]['kaynak']), -x[0], len(x[1]['ad'])))
        if en:
            adaylar[p['id']] = en[:5]
        elif alt:
            alt.sort(key=lambda x: -x[0])
            zayif[p['id']] = alt[:3]
    print('  zayif oneri uretilen urun: %d' % len(zayif))

    # kural 5: bir fotograf tek urune (kopya grubu haric)
    sahip, sonuc, zayif_sonuc = {}, {}, {}
    ay_sayisi = {p['id']: len(p['_ay']) for p in cat}
    for pid, en in sorted(adaylar.items(),
                          key=lambda kv: (-ay_sayisi.get(kv[0], 0), -kv[1][0][0])):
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
                break

    by_id = {p['id']: p for p in cat}
    kademe = defaultdict(int)
    out = []
    for pid, (sk, s) in list(sonuc.items()) + list(zayif_sonuc.items()):
        p = by_id[pid]
        if pid in zayif_sonuc:
            k = 'ZAYIF'
        else:
            k = 'YUKSEK' if sk >= 0.85 else ('ORTA' if sk >= 0.68 else 'DUSUK')
        kademe[k] += 1
        out.append({'id': pid, 'marka': p['brand'], 'ad': p['name'], 'guven': k, 'puan': sk,
                    'kaynak': s['kaynak'], 'katman': kat(s['kaynak']),
                    'kaynak_ad': s['ad'], 'kaynak_tam_ad': s['tam_ad'],
                    'foto': s['foto'], 'urun_url': s['urun_url']})
    out.sort(key=lambda x: (x['marka'], x['ad']))

    print('YENI ADAY FOTOGRAF: %d urun' % len(out))
    for k in ['YUKSEK', 'ORTA', 'DUSUK', 'ZAYIF']:
        print('   %-7s %4d' % (k, kademe[k]))
    kk = defaultdict(int)
    for x in out:
        kk[x['kaynak']] += 1
    print('   kaynak:', dict(kk))
    print('   (ZAYIF = esik alti, yalnizca baska adayi olmayan urunlere verildi;')
    print('    otomatik uygulanmaz, panelde onay bekler)')
    print('\nHIC ADAY CIKMAYAN: %d urun' % (len(hedef) - len(out)))
    eks = defaultdict(int)
    for p in hedef:
        if p['id'] not in sonuc and p['id'] not in zayif_sonuc:
            eks[p['brand']] += 1
    for b, c in sorted(eks.items(), key=lambda kv: -kv[1])[:14]:
        print('   %-24s %4d' % (b, c))

    json.dump(out, open('analiz/yeni_fotograflar.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    with io.open('analiz/yeni_fotograflar.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['urun_id', 'marka', 'urun_adi', 'guven', 'puan', 'kaynak',
                    'kaynak_urun_adi', 'fotograf_adresi', 'kaynak_sayfa'])
        for x in out:
            w.writerow([x['id'], x['marka'], x['ad'], x['guven'], x['puan'], x['kaynak'],
                        x['kaynak_tam_ad'], x['foto'], x['urun_url']])
    print('\n-> analiz/yeni_fotograflar.csv + .json')


if __name__ == '__main__':
    main()
