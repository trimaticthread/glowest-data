# -*- coding: utf-8 -*-
"""Veri seti 2026-11: tek ürün ya da marka kaydını doğrulayıp atomik yazar (veri kaybı olmasın diye).

    python analiz/100_kaydet.py urun  kayit.json [--guncelle]
    python analiz/100_kaydet.py marka kayit.json [--guncelle]
kayit.json tek nesne ya da nesne listesi olabilir. Var olan kayıt --guncelle olmadan ezilmez.
Kayıtlar: Desktop/GlowGuide_Rapor/veri-seti-2026-11/kayit/{urun,marka}/<anahtar>.json
"""
import os, sys, json, io, re, datetime

D = r'C:/Users/Trimatic/Desktop/GlowGuide_Rapor/veri-seti-2026-11'
URUN = ['kimlik', 'marka', 'katalog_adi', 'guncel_ad', 'durum', 'resmi_url', 'kategori', 'alt_tur', 'hacim', 'cilt_tipi',
        'inci', 'inci_url', 'ana_icerikler', 'iddialar', 'kullanim', 'uyarilar', 'fiyat_tl', 'fiyat_satici', 'fiyat_url',
        'barkod', 'erisim_tarihi', 'not']
MARKA = ['marka', 'vegan', 'vegan_kaynak', 'hayvan_deneyi', 'hayvan_deneyi_kaynak', 'cin_satis', 'cin_kaynak', 'erisim_tarihi', 'not']
SEC = {
    'durum': {'SATISTA', 'ADI_DEGISTI', 'URETIMDEN_KALKTI', 'TURKIYEDE_YOK', 'BULUNAMADI'},
    'kategori': {'sunscreen', 'cleanser', 'toner', 'serum', 'moisturizer', 'peeling', 'mask', 'other', ''},
    'vegan': {'TUM_URUNLER', 'BAZI_URUNLER', 'HAYIR', 'BULUNAMADI'},
    'hayvan_deneyi': {'YOK_SERTIFIKALI', 'YOK_BEYAN', 'VAR', 'BULUNAMADI'},
    'cin_satis': {'EVET', 'HAYIR', 'BULUNAMADI'},
}
GUV = lambda s: re.sub(r'[^\w.-]+', '_', s, flags=re.U).strip('_')
KONTROL = re.compile('[' + ''.join(chr(c) for c in list(range(0, 9)) + [11, 12] + list(range(14, 32))) + ']')   # Excel'e girmeyen kontrol karakterleri


def denetle(tur, k):
    alan = URUN if tur == 'urun' else MARKA
    fazla = set(k) - set(alan)
    if fazla: return 'bilinmeyen alan: %s' % sorted(fazla)
    for a in alan:
        v = k.get(a, '')
        if v is None: v = ''
        if isinstance(v, list): v = '\n'.join('- ' + str(x).lstrip('- ') for x in v if str(x).strip())
        k[a] = KONTROL.sub('', str(v)).strip()
    for a, izin in SEC.items():
        if a in k and k[a] not in izin: return '%s geçersiz: %r' % (a, k[a])
    if not k['erisim_tarihi']: k['erisim_tarihi'] = datetime.date.today().isoformat()
    if tur == 'urun':
        if not k['kimlik']: return 'kimlik boş'
        if k['durum'] == 'ADI_DEGISTI' and not k['guncel_ad']: return 'ADI_DEGISTI ama guncel_ad boş'
        if k['inci'] and k['inci'] != 'BULUNAMADI' and not k['inci_url']: return 'inci var ama inci_url boş'
        if k['fiyat_tl'] and k['fiyat_tl'] != 'BULUNAMADI' and not k['fiyat_url']: return 'fiyat var ama fiyat_url boş'
        if k['durum'] == 'SATISTA' and not k['resmi_url'] and not k['fiyat_url']: return 'SATISTA ama hiç kaynak url yok'
    else:
        if not k['marka']: return 'marka boş'
        for a in ('vegan', 'hayvan_deneyi', 'cin_satis'):
            if k[a] not in ('', 'BULUNAMADI') and not k[a.replace('_satis', '') + '_kaynak' if a != 'cin_satis' else 'cin_kaynak']:
                return '%s dolu ama kaynağı boş' % a
    return None


def yaz(tur, k, guncelle):
    hata = denetle(tur, k)
    if hata: return 'HATA %s: %s' % (k.get('kimlik') or k.get('marka'), hata)
    p = os.path.join(D, 'kayit', tur, GUV(k['kimlik'] if tur == 'urun' else k['marka']) + '.json')
    if os.path.exists(p) and not guncelle: return 'ATLANDI (var, --guncelle yok) %s' % p
    if os.path.exists(p):                                           # eski sürüm saklanır
        os.makedirs(os.path.join(D, 'kayit', '_eski'), exist_ok=True)
        os.replace(p, os.path.join(D, 'kayit', '_eski', os.path.basename(p)[:-5] + datetime.datetime.now().strftime('_%Y%m%d%H%M%S.json')))
    t = p + '.tmp'
    with io.open(t, 'w', encoding='utf-8') as f: json.dump(k, f, ensure_ascii=False, indent=1)
    os.replace(t, p)
    return 'OK %s' % os.path.basename(p)


if __name__ == '__main__':
    tur, yol = sys.argv[1], sys.argv[2]
    assert tur in ('urun', 'marka')
    v = json.load(io.open(yol, encoding='utf-8-sig'))
    for k in (v if isinstance(v, list) else [v]): print(yaz(tur, k, '--guncelle' in sys.argv))
