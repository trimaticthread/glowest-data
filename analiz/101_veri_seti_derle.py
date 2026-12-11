# -*- coding: utf-8 -*-
"""Veri seti 2026-11: iş sırasını kurar, kayıtlardan urunler.csv / markalar.csv / Excel / _CHECKPOINT.md üretir.

    python analiz/101_veri_seti_derle.py sira     (bir kez: _girdi/Katalog.xlsx -> is_sirasi.csv)
    python analiz/101_veri_seti_derle.py          (kayit/ -> csv + xlsx + checkpoint; istendiği kadar çalıştırılır)
Kayıtlar yalnız 100_kaydet.py ile yazılır; bu betik kayıtlara dokunmaz.
"""
import os, sys, io, csv, json, glob, datetime, collections, importlib.util
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
TEMIZ = lambda v: ILLEGAL_CHARACTERS_RE.sub('', v) if isinstance(v, str) else v

D = r'C:/Users/Trimatic/Desktop/GlowGuide_Rapor/veri-seti-2026-11'
sp = importlib.util.spec_from_file_location('k', os.path.join(os.path.dirname(os.path.abspath(__file__)), '100_kaydet.py'))
K = importlib.util.module_from_spec(sp); sp.loader.exec_module(K)
ONCE_BIO = {'Photoderm Spray Invisible SPF50+ 200 ML', 'Sébium Foaming Gel Refill', 'Sébium Hydra Cleanser', 'Sébium Kerato+ SPF30'}


def sira():
    p = os.path.join(D, 'is_sirasi.csv')
    assert not os.path.exists(p), 'is_sirasi.csv zaten var'
    R = list(openpyxl.load_workbook(os.path.join(D, '_girdi', 'Katalog.xlsx'), read_only=True).active.iter_rows(values_only=True))[1:]
    on = lambda r: r[1] == 'Uygulamada yok (yeni)' or (r[2] == 'Bioderma' and r[3] in ONCE_BIO)
    S = sorted(R, key=lambda r: (0 if on(r) else 1, r[2].lower(), r[3].lower()))
    with io.open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['sira', 'asama', 'kimlik', 'grup', 'marka', 'katalog_adi', 'foto'])
        for i, r in enumerate(S, 1): w.writerow([i, 1 if on(r) else 2, r[0], r[1], r[2], r[3], '_girdi/' + r[4]])
    print('is_sirasi', len(S), '| asama1', sum(on(r) for r in R))


def oku(tur):
    return [json.load(io.open(p, encoding='utf-8')) for p in sorted(glob.glob(os.path.join(D, 'kayit', tur, '*.json')))]


def xl_sayfa(wb, ad, bas, satirlar, gen):
    a = wb.create_sheet(ad); a.append(bas)
    for c in a[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='7A3E9D')
    for s in satirlar: a.append([TEMIZ(x) for x in ([s.get(b, '') for b in bas] if isinstance(s, dict) else s)])
    for i, b in enumerate(bas): a.column_dimensions[openpyxl.utils.get_column_letter(i + 1)].width = gen.get(b, 18)
    for row in a.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical='top')
    a.freeze_panes = 'A2'; a.auto_filter.ref = a.dimensions


BASLIK = {'kimlik': 'Ürün kimliği', 'marka': 'Marka', 'katalog_adi': 'Katalogdaki adı', 'guncel_ad': 'Güncel adı',
          'durum': 'Durum', 'resmi_url': 'Resmi sayfa', 'kategori': 'Kategori', 'alt_tur': 'Alt tür', 'hacim': 'Hacim',
          'cilt_tipi': 'Cilt tipi', 'inci': 'İçerik listesi (INCI)', 'inci_url': 'INCI kaynağı', 'ana_icerikler': 'Öne çıkan içerikler',
          'iddialar': 'Ne vaat ediyor', 'kullanim': 'Kullanım', 'uyarilar': 'Uyarılar', 'fiyat_tl': 'Fiyat (TL)',
          'fiyat_satici': 'Fiyat kaynağı', 'fiyat_url': 'Fiyat sayfası', 'barkod': 'Barkod', 'erisim_tarihi': 'Erişim tarihi',
          'not': 'Not', 'vegan': 'Vegan', 'vegan_kaynak': 'Vegan kaynağı', 'hayvan_deneyi': 'Hayvan deneyi',
          'hayvan_deneyi_kaynak': 'Hayvan deneyi kaynağı', 'cin_satis': "Çin'de satış", 'cin_kaynak': 'Çin kaynağı'}
DEGER = {'SATISTA': 'Satışta', 'ADI_DEGISTI': 'Adı değişti (satışta)', 'URETIMDEN_KALKTI': 'Üretimden kalktı',
         'TURKIYEDE_YOK': "Türkiye'de yok", 'BULUNAMADI': 'Bulunamadı', 'TUM_URUNLER': 'Tüm ürünler', 'BAZI_URUNLER': 'Bazı ürünler',
         'HAYIR': 'Hayır', 'EVET': 'Evet', 'YOK_SERTIFIKALI': 'Yok (sertifikalı)', 'YOK_BEYAN': 'Yok (marka beyanı)', 'VAR': 'Var',
         'sunscreen': 'Güneş koruyucu', 'cleanser': 'Temizleyici', 'toner': 'Tonik', 'serum': 'Serum', 'moisturizer': 'Nemlendirici',
         'peeling': 'Peeling', 'mask': 'Maske', 'other': 'Diğer'}
KOYU, ACIK, CIZGI = '5B2C83', 'F6F1FA', 'D9CCE3'


def guzel_sayfa(wb, ad, alanlar, satirlar, gen, aciklama=None):
    """Türkçe başlıklı, biçimli sayfa. satirlar: dict listesi (alan adlarıyla)."""
    from openpyxl.styles import Border, Side
    a = wb.create_sheet(ad); bas = 1
    if aciklama:
        a.cell(1, 1, aciklama).font = Font(italic=True, color='555555'); bas = 3
    for j, al in enumerate(alanlar, 1):
        c = a.cell(bas, j, BASLIK.get(al, al)); c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor=KOYU)
        c.alignment = Alignment(wrap_text=True, vertical='center')
    ince = Side(style='thin', color=CIZGI)
    for i, s in enumerate(satirlar, bas + 1):
        for j, al in enumerate(alanlar, 1):
            v = TEMIZ(s.get(al, ''))
            if al in ('durum', 'kategori', 'vegan', 'hayvan_deneyi', 'cin_satis'): v = DEGER.get(v, v)
            if al == 'fiyat_tl':
                try: v = float(v)
                except (TypeError, ValueError): pass
            c = a.cell(i, j, v)
            c.alignment = Alignment(wrap_text=True, vertical='top'); c.border = Border(bottom=ince)
            if al == 'fiyat_tl' and isinstance(v, float): c.number_format = '#,##0.00 "TL"'
            if al.endswith('url') and isinstance(v, str) and v.startswith('http'):
                c.hyperlink = v.split(' | ')[0]; c.font = Font(color='1F5FAD', underline='single')
            if i % 2 == 0: c.fill = PatternFill('solid', fgColor=ACIK)
        a.row_dimensions[i].height = 60 if len(alanlar) > 8 else None
    a.row_dimensions[bas].height = 32
    for j, al in enumerate(alanlar, 1): a.column_dimensions[openpyxl.utils.get_column_letter(j)].width = gen.get(al, 16)
    a.freeze_panes = a.cell(bas + 1, 3 if len(alanlar) > 8 else 1)
    a.auto_filter.ref = '%s:%s%d' % (a.cell(bas, 1).coordinate, openpyxl.utils.get_column_letter(len(alanlar)), bas + len(satirlar))
    a.page_setup.orientation = 'landscape'; a.page_setup.fitToWidth = 1; a.sheet_properties.pageSetUpPr.fitToPage = True
    a.page_setup.fitToHeight = 0; a.print_title_rows = '%d:%d' % (bas, bas)
    return a


def derle():
    I = list(csv.DictReader(io.open(os.path.join(D, 'is_sirasi.csv'), encoding='utf-8-sig')))
    U = {k['kimlik']: k for k in oku('urun')}; M = {k['marka']: k for k in oku('marka')}
    tum_marka = sorted({r['marka'] for r in I}, key=str.lower)
    cp_ = os.path.join(D, '_tmp', 'cikarilacak.json')
    CIK = {r[0]: r for r in json.load(io.open(cp_, encoding='utf-8'))} if os.path.exists(cp_) else {}
    ku = [U[r['kimlik']] for r in I if r['kimlik'] in U]
    kal = [k for k in ku if k['kimlik'] not in CIK]                       # uygulamada kalacaklar
    cik = [dict(U[r['kimlik']], **{'neden': CIK[r['kimlik']][2], 'aciklama': CIK[r['kimlik']][3]}) for r in I if r['kimlik'] in CIK]
    for ad, alan, sat in (('urunler.csv', K.URUN, kal), ('markalar.csv', K.MARKA, [M[m] for m in tum_marka if m in M]),
                          ('cikarilanlar.csv', ['neden', 'aciklama'] + K.URUN, cik)):
        t = os.path.join(D, ad + '.tmp')
        with io.open(t, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, alan); w.writeheader(); [w.writerow({x: s.get(x, '') for x in alan}) for s in sat]
        os.replace(t, os.path.join(D, ad))
    say = collections.Counter(U[r['kimlik']]['durum'] for r in I if r['kimlik'] in U)
    inci_yok = sum(1 for k in U.values() if k['inci'] in ('', 'BULUNAMADI'))
    son = max((int(r['sira']) for r in I if r['kimlik'] in U), default=0)
    eksik_ara = [r['kimlik'] for r in I if int(r['sira']) < son and r['kimlik'] not in U]
    kalan_m = [m for m in tum_marka if m not in M]
    dolu = lambda v: v not in ('', 'BULUNAMADI')
    # Excel
    wb = openpyxl.Workbook(); o = wb.active; o.title = 'Özet'
    o['A1'] = 'GlowGuide Veri Seti — Kasım 2026'; o['A1'].font = Font(bold=True, size=16, color=KOYU)
    o['A2'] = 'Güncelleme: ' + datetime.datetime.now().strftime('%d.%m.%Y %H:%M') + '   •   Kaynak: markaların resmi siteleri ve Türkiye satıcıları'
    o['A2'].font = Font(italic=True, color='555555')
    gost = [('Katalogdaki ürün', len(ku)), ('Uygulamada kalacak ürün', len(kal)), ('Çıkarılacak ürün', len(cik)),
            ('İçerik listesi olan (kalacaklar)', sum(dolu(k['inci']) for k in kal)), ('Fiyatı olan (kalacaklar)', sum(dolu(k['fiyat_tl']) for k in kal)),
            ('Adı değişen (yeni adıyla)', sum(k['durum'] == 'ADI_DEGISTI' for k in kal)), ('Marka', len(M))]
    for i, (g, n) in enumerate(gost, 4):
        o.cell(i, 1, g).font = Font(bold=True); o.cell(i, 2, n).alignment = Alignment(horizontal='right')
    sat_kal = len(kal); r0 = 4 + len(gost) + 1
    o.cell(r0, 1, 'Marka bazında (uygulamada kalacak ürünler)').font = Font(bold=True, size=12, color=KOYU)
    mb = ['Marka', 'Ürün', 'İçerik listesi var', 'Fiyat var', 'Çıkarılacak']
    for j, b in enumerate(mb, 1):
        c = o.cell(r0 + 1, j, b); c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor=KOYU)
    for i, m in enumerate(tum_marka, r0 + 2):
        km = [k for k in kal if k['marka'] == m]
        for j, v in enumerate([m, len(km), sum(dolu(k['inci']) for k in km), sum(dolu(k['fiyat_tl']) for k in km),
                               sum(1 for k in cik if k['marka'] == m)], 1):
            c = o.cell(i, j, v)
            if i % 2 == 0: c.fill = PatternFill('solid', fgColor=ACIK)
    for col, w in zip('ABCDE', (34, 12, 18, 12, 12)): o.column_dimensions[col].width = w
    gen = {'kimlik': 22, 'marka': 16, 'katalog_adi': 38, 'guncel_ad': 34, 'inci': 70, 'iddialar': 42, 'kullanim': 38, 'uyarilar': 38,
           'resmi_url': 28, 'inci_url': 28, 'fiyat_url': 28, 'not': 50, 'ana_icerikler': 30, 'alt_tur': 22, 'cilt_tipi': 20,
           'fiyat_tl': 14, 'fiyat_satici': 18, 'barkod': 16, 'kategori': 15, 'durum': 16, 'neden': 22, 'aciklama': 60}
    guzel_sayfa(wb, 'Ürünler', K.URUN, kal, gen)
    guzel_sayfa(wb, 'Markalar', K.MARKA, [M[m] for m in tum_marka if m in M],
                {'marka': 20, 'vegan_kaynak': 36, 'hayvan_deneyi_kaynak': 36, 'cin_kaynak': 36, 'not': 60, 'hayvan_deneyi': 18},
                'Hayvan deneyi: PETA ile marka beyanı çelişen markalarda bilgi yalnız not olarak tutulur, uygulamaya eklenmez.')
    BASLIK.update({'neden': 'Neden', 'aciklama': 'Açıklama'})
    guzel_sayfa(wb, 'Çıkarılacaklar', ['kimlik', 'marka', 'katalog_adi', 'neden', 'aciklama', 'durum', 'not'], cik, gen,
                'Kopya, kapsam dışı ve Türkiye\'de satılmayan ürünler. Kayıtları silinmedi; uygulamadan çıkarılacak.')
    kisa = ['kimlik', 'marka', 'katalog_adi', 'guncel_ad', 'durum', 'inci_url', 'fiyat_tl', 'fiyat_satici', 'not']
    guzel_sayfa(wb, 'Adı değişen', kisa, [k for k in kal if k['durum'] == 'ADI_DEGISTI'], gen)
    guzel_sayfa(wb, 'Eksik içerik listesi', kisa, [k for k in kal if not dolu(k['inci'])], gen,
                'Hiçbir kaynakta tam içerik listesi bulunamayan ürünler; aranan yerler Not sütununda.')
    guzel_sayfa(wb, 'Eksik fiyat', kisa, [k for k in kal if not dolu(k['fiyat_tl'])], gen,
                'Ürün sayfası açık ama fiyat görünmüyor ya da yıllar önceki fiyat; görünen eski fiyat Not sütununda.')
    kp = os.path.join(D, '_tmp', 'karar.json')
    if os.path.exists(kp):
        BASLIK.update({'k0': 'Konu', 'k1': 'Kayıt 1', 'k2': 'Kayıt 2', 'k3': 'Açıklama', 'k4': 'Karar'})
        guzel_sayfa(wb, 'Kararlar', ['k0', 'k1', 'k2', 'k3', 'k4'],
                    [dict(zip(['k0', 'k1', 'k2', 'k3', 'k4'], r)) for r in json.load(io.open(kp, encoding='utf-8'))],
                    {'k0': 14, 'k1': 34, 'k2': 26, 'k3': 80, 'k4': 50})
    t = os.path.join(D, 'GlowGuide_Veri_Seti.tmp.xlsx'); wb.save(t); os.replace(t, os.path.join(D, 'GlowGuide_Veri_Seti.xlsx'))
    # checkpoint (rapor bölümü korunur)
    cp = os.path.join(D, '_CHECKPOINT.md'); rapor = ''
    if os.path.exists(cp):
        x = io.open(cp, encoding='utf-8').read(); i = x.find('## Rapor günlüğü')
        rapor = x[i:] if i >= 0 else ''
    son_k = next((r for r in I if int(r['sira']) == son), None)
    txt = ['# Veri seti 2026-11 — checkpoint', '', 'Güncelleme: ' + datetime.datetime.now().strftime('%d.%m.%Y %H:%M'), '',
           '- Ürün: %d / %d işlendi, kalan %d' % (len(U), len(I), len(I) - len(U)),
           '- Durumlar: ' + ', '.join('%s %d' % kv for kv in sorted(say.items())),
           '- İçerik listesi bulunamayan: %d' % inci_yok,
           '- Marka: %d / %d (kalan: %s)' % (len(M), len(tum_marka), ', '.join(kalan_m) or '-'),
           '- Son işlenen (sıraya göre): %s' % ('%s #%s %s — %s' % (son_k['kimlik'], son, son_k['marka'], son_k['katalog_adi']) if son_k else '-'),
           '- Sırada atlanmış kimlik: %d %s' % (len(eksik_ara), ' '.join(eksik_ara[:30])), '',
           'Devam: is_sirasi.csv sırasıyla, kayit/urun/<kimlik>.json olmayan ilk üründen. Kayıt yazımı: analiz/100_kaydet.py.', '']
    t = cp + '.tmp'; io.open(t, 'w', encoding='utf-8').write('\n'.join(txt) + '\n' + (rapor or '## Rapor günlüğü\n')); os.replace(t, cp)
    print('\n'.join(txt[4:10]))


if __name__ == '__main__':
    sira() if sys.argv[1:] == ['sira'] else derle()
