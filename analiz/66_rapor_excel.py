# -*- coding: utf-8 -*-
"""Uygulamadaki urun listesi ile fotograf calismasinin karsilastirma raporu (Excel + eslesenler md).

    python analiz/66_rapor_excel.py
Girdi : analiz/guncel/_sistem_karsilastirma.csv (64_sistem_karsilastir.py), guncel-fotograflar/_BEKLEYENLER_TUMU.csv,
        guncel-fotograflar/*/_liste.csv, analiz/guncel/_sistem_liste.json
Cikti : Masaustu/GlowGuide_Rapor/1_GlowGuide_Fotograf_Raporu.xlsx, 2_Fotografi_Hazir_Urunler.md
        (zip ve klasor duzeni: analiz/67_teslim_paketi.py)
"""
import io, csv, glob, os, re, json, datetime, collections
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.formatting.rule import FormulaRule

MASA = r'C:/Users/Trimatic/Desktop/GlowGuide_Rapor'
os.makedirs(MASA, exist_ok=True)
TARIH = datetime.date.today().strftime('%d.%m.%Y')
YASAK = re.compile(r'[\\/:*?"<>|]+')

# ---------- veri ----------
K = list(csv.DictReader(io.open('analiz/guncel/_sistem_karsilastirma.csv', encoding='utf-8-sig')))
KAT = {s['no']: s['kat'] for s in json.load(open('analiz/guncel/_sistem_liste.json', encoding='utf-8'))}
TES = {}
for f in glob.glob('guncel-fotograflar/*/_liste.csv'):
    for r in csv.DictReader(io.open(f, encoding='utf-8-sig')):
        TES[r['Urun kimligi']] = r
BT = {r['Ürün kimliği']: r for r in csv.DictReader(io.open('guncel-fotograflar/_BEKLEYENLER_TUMU.csv', encoding='utf-8-sig'))}
KDF = {}            # 82_kapsam_ayir.py: fotografi olan ama kullanilmayacak urunler (ana setten ayrildi)
for f in glob.glob('kapsam-disi-fotograflar/*/_liste.csv'):
    for r in csv.DictReader(io.open(f, encoding='utf-8-sig')):
        KDF[r['Urun kimligi']] = r

GRUP = {   # _BEKLEYENLER_TUMU grup basliginin ilk rakami (60_bekleyen_ana.py) -> (rapordaki durum, kisa aciklama)
    '1': ('Onayınızı bekliyor', 'Kayıttan hangi ürün / ton / çeşit kastedildiği anlaşılmıyor ya da önerilen Türkiye karşılığının '
                                'aynı ürün olduğu kesin değil; sizin seçmeniz gerekiyor'),
    '2': ('Kopya kayıt', 'Aynı ürün uygulamada iki kez var ve asıl kaydın da kurala uyan fotoğrafı henüz yok; asıl kaydın fotoğrafı '
                         'bulununca bu kayda da verilir'),
    '3': ('Adı değişti', 'Ürün bugün yeni adıyla satılıyor (eski ve yeni adı "Adı Değişenler" sayfasında); '
                         'yeni adıyla kurala uyan fotoğrafı henüz bulunamadı'),
    '4': ('Üretimden kalktı', 'Üretimden kalktı / satışı durduruldu: Türkiye mağazalarında ve markanın resmi sitesinde yok '
                              '(Google AI Modu ile de kontrol edildi); uygulamada tutulup tutulmayacağı size kalmış'),
    '5': ("Türkiye'de satılmıyor", 'Yalnız yurt dışında (ABD, Asya, Latin Amerika ya da Avrupa) satılan ürün; Türkiye mağazalarında yok'),
    '6': ('Doğrulanmadı', "Türkiye'de bulunamadı; üretimden mi kalktı, yurt dışında mı satılıyor henüz kesinleşmedi"),
    '7': ('Uygun fotoğraf yok', 'Ürün satılıyor ama kurala uyan (tek ürün, beyaz zemin, net, süssüz, kutusuz) fotoğrafı bulunamadı'),
}
ADI = json.load(open('analiz/guncel/ai_mod/ad_degisti.json', encoding='utf-8'))   # yeni adiyla teslim edilenler (70)
ALT = {'kutuyla': 'Kutulu', 'süslü': 'Süslü / rozetli', 'küçük': 'Küçük / bulanık', 'zemin': 'Zemin / kenar sorunu',
       'Diğer': 'Diğer kalite sorunu', 'erişimi': 'Site erişimi engelli'}


def alt_tur(g):
    for k, v in ALT.items():
        if k in g:
            return v
    return ''


satir = []          # tum urunler (uygulamadaki 1923)
for r in K:
    if not r['No']:
        continue
    no, k = int(r['No']), r['Ürün kimliği']
    d = {'No': no, 'Marka': r['Marka'], 'Ürün adı': r['Uygulamadaki ad'], 'Kategori': (KAT.get(no) or '').replace('—', ''),
         'Durum': '', 'Alt neden': '', 'Neden (ayrıntı)': '', 'Ne gerekiyor': '', 'Fotoğraf dosyası': '', 'Fotoğraf kaynağı': '',
         'Raftaki adı': '', 'Bekleyenler listesinde': '', 'Ürün kimliği': k, 'Yeni adı': '', 'Not': ''}
    if k in TES:
        t = TES[k]
        d.update({'Durum': 'Fotoğraf hazır', 'Fotoğraf dosyası': '%s/%s' % (r['Marka'], t['Dosya']),
                  'Fotoğraf kaynağı': t['Fotograf kaynagi'], 'Raftaki adı': t['Raftaki adi (Turkiye)'],
                  'Bekleyenler listesinde': 'Hayır', 'Yeni adı': ADI[k]['yeni_ad'] if k in ADI else '', 'Not': t.get('Not', '')})
    elif k in KDF:
        t = KDF[k]; nd = t['Neden']
        drm = ('Kapsam dışı' if nd.startswith('Şeyma') else "Türkiye'de satılmıyor" if "bulunamadı" in nd
               else 'Üretimden kalktı' if 'kalktı' in nd else 'Doğrulanmadı')
        d.update({'Durum': drm, 'Alt neden': 'Fotoğrafı var, ayrıldı', 'Neden (ayrıntı)': nd,
                  'Ne gerekiyor': 'Uygulamadan çıkarılabilir' if drm == 'Kapsam dışı' else 'Uygulamada kalsın mı karar verin',
                  'Fotoğraf dosyası': 'kapsam-disi-fotograflar/%s/%s' % (r['Marka'], t['Dosya']),
                  'Fotoğraf kaynağı': t['Fotograf kaynagi'], 'Raftaki adı': t['Raftaki adi (Turkiye)'],
                  'Bekleyenler listesinde': 'Hayır', 'Not': t.get('Not', '')})
    elif k in BT:
        b = BT[k]
        gr = GRUP[b['Grup'][0]]
        d.update({'Durum': gr[0], 'Alt neden': alt_tur(b['Grup']) if b['Grup'][0] == '7' else '',
                  'Neden (ayrıntı)': b['Neden'], 'Ne gerekiyor': b['Ne gerekiyor'], 'Bekleyenler listesinde': 'Evet',
                  'Yeni adı': b.get('Yeni ad', '')})
    else:
        d.update({'Durum': 'Takipte değil', 'Bekleyenler listesinde': 'Hayır',
                  'Neden (ayrıntı)': 'Ne fotoğrafı hazır ne de bekleyenler listesinde'})
    satir.append(d)
# Şeyma'nin kapsam kurali (72_kapsam.py): misel su, kagit maske, akne urunu
KD = {r['urun_id']: r for r in csv.DictReader(io.open('analiz/guncel/_kapsam_disi.csv', encoding='utf-8-sig'))
      if r['seviye'] != 'tutuldu'}             # 29.10 kullanıcı: akne ürünleri katalogda tutulur
for d in satir:
    x = KD.get(d['Ürün kimliği'])
    d['Şeyma kuralı'] = ('%s — %s' % (x['tur'], 'kapsam dışı' if x['seviye'] == 'kesin' else 'sınırda (karar)')) if x else ''
# Türkiye pazari (78_tr_pazar.py): fotografi yurt disi siteden alinan teslimli urunler Turkiye'de satiliyor mu
TRP = {r['urun_id']: r['tr_sonuc'] for r in csv.DictReader(io.open('analiz/guncel/_tr_pazar.csv', encoding='utf-8-sig'))}
for d in satir:
    v = TRP.get(d['Ürün kimliği'], '')
    d['Türkiye pazarı'] = ('Türkiye\'de bulunamadı' if v == 'yok' else ('satışta' if v.startswith('var') else '')) if d['Durum'] == 'Fotoğraf hazır' else ''
TAI = {r['urun_id']: r for r in csv.DictReader(io.open('analiz/guncel/_tr_pazar_ai.csv', encoding='utf-8-sig'))}  # 79: AI Modu + magaza
TAD = {'var': 'satışta', 'adi_degisti': 'yeni adıyla satışta', 'yurt_disi': 'Türkiye\'de bulunamadı', 'kalkti': 'üretimden kalktı',
       'dogrulanamadi': 'doğrulanamadı'}
TRYOK = ('Türkiye\'de bulunamadı', 'üretimden kalktı', 'doğrulanamadı')
for d in satir:
    a = TAI.get(d['Ürün kimliği'])
    if a and d['Durum'] == 'Fotoğraf hazır':
        d['Türkiye pazarı'] = TAD[a['sonuc']]
        d['TR notu'] = a['not']
# yeni urunler (uygulamada olmayan): analiz/guncel/yeni_marka/<Marka>_liste.csv (74_yeni_teslim.py)
YD = {'teslim': 'Fotoğraf hazır', 'bekle': 'Fotoğraf bekliyor', 'elendi': 'Elendi'}
yeni = []
for f in sorted(glob.glob('analiz/guncel/yeni_marka/*_liste.csv')):
    mk = os.path.basename(f)[:-len('_liste.csv')]
    for r in csv.DictReader(io.open(f, encoding='utf-8-sig')):
        dosya = os.path.join('yeni-urunler', mk, YASAK.sub('-', r['ad']).strip(' .')[:150] + '.jpg')
        dosya = dosya if (r['durum'] == 'teslim' and os.path.exists(dosya)) else ''
        yeni.append({'Marka': mk, 'Ürün adı': r['ad'], 'Tür': r['tur'], 'Durum': YD[r['durum']],
                     'Not / neden': r['not'], 'Raftaki adı (Türkiye)': r['raftaki_ad'] if r['durum'] == 'teslim' else '',
                     'Satıldığı yerler': r['magazalar'], 'Fotoğraf kaynağı': r['kaynak'],
                     'Fotoğraf dosyası': dosya.replace(os.sep, '/').replace('yeni-urunler/', 'YENİ ÜRÜNLER/') if dosya else ''})
uyg = {d['Ürün kimliği'] for d in satir}
fazla = [r for r in K if not r['No']]                         # bizde var, uygulamada yok
bt_disi = [b for k, b in BT.items() if k not in uyg]         # bekleyenler tumu'nde olup uygulamada olmayan

# ---------- stil ----------
F = 'Arial'
LACI, GRI, BEYAZ = '1F3864', 'F2F2F2', 'FFFFFF'
RENK = {'Fotoğraf hazır': ('E2EFDA', '375623'), 'Onayınızı bekliyor': ('FFF2CC', '7F6000'),
        'Kopya kayıt': ('DDEBF7', '1F4E78'), 'Adı değişti': ('E4DFEC', '5B2C6F'),
        'Üretimden kalktı': ('D9D9D9', '262626'), "Türkiye'de satılmıyor": ('F4E6D0', '7F5F00'),
        'Doğrulanmadı': ('EDEDED', '404040'),
        'Uygun fotoğraf yok': ('FCE4D6', '833C0B'), 'Takipte değil': ('FFC7CE', '9C0006'),
        'Kapsam dışı': ('EDEDED', '595959')}
ince = Side(style='thin', color='BFBFBF')
CER = Border(left=ince, right=ince, top=ince, bottom=ince)


def baslik(ws, metin, alt, genislik):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=genislik)
    ws['A1'] = metin
    ws['A1'].font = Font(name=F, size=16, bold=True, color=BEYAZ)
    ws['A1'].fill = PatternFill('solid', fgColor=LACI)
    ws['A1'].alignment = Alignment(vertical='center', indent=1)
    ws.row_dimensions[1].height = 32
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=genislik)
    ws['A2'] = alt
    ws['A2'].font = Font(name=F, size=10, italic=True, color='595959')
    ws['A2'].alignment = Alignment(vertical='center', indent=1, wrap_text=True)
    ws.row_dimensions[2].height = 30


def tablo(ws, bas, satirlar, ilk, ad, gen, sar=(), durum_sut=None):
    for j, h in enumerate(bas, 1):
        ws.cell(ilk, j, h)
    for i, s in enumerate(satirlar, ilk + 1):
        for j, h in enumerate(bas, 1):
            c = ws.cell(i, j, s[h] if isinstance(s, dict) else s[j - 1])
            c.font = Font(name=F, size=10)
            c.alignment = Alignment(vertical='top', wrap_text=h in sar)
            c.border = CER
    son = ilk + max(1, len(satirlar))
    ref = 'A%d:%s%d' % (ilk, get_column_letter(len(bas)), son)
    t = Table(displayName=ad, ref=ref)
    t.tableStyleInfo = TableStyleInfo(name='TableStyleMedium2', showRowStripes=True)
    ws.add_table(t)
    for j, h in enumerate(bas, 1):
        c = ws.cell(ilk, j)
        c.font = Font(name=F, size=10, bold=True, color=BEYAZ)
        c.alignment = Alignment(vertical='center', wrap_text=True)
        ws.column_dimensions[get_column_letter(j)].width = gen.get(h, 14)
    ws.row_dimensions[ilk].height = 30
    ws.freeze_panes = ws.cell(ilk + 1, 3)
    if durum_sut:
        L = get_column_letter(bas.index(durum_sut) + 1)
        for dur, (bg, fg) in RENK.items():
            ws.conditional_formatting.add('%s%d:%s%d' % (L, ilk + 1, L, son),
                                          FormulaRule(formula=['$%s%d="%s"' % (L, ilk + 1, dur)],
                                                      fill=PatternFill('solid', fgColor=bg), font=Font(color=fg, bold=True)))
    return son


wb = Workbook()
# ---------- 1. Ozet ----------
oz = wb.active
oz.title = 'Özet'
oz.sheet_view.showGridLines = False
baslik(oz, 'GlowGuide — Ürün Fotoğrafı Durum Raporu',
       'Uygulamanın 18 Ekim 2026 ürün dökümü (%d ürün) ile güncel raf fotoğrafı çalışmasının karşılaştırması. Rapor tarihi: %s. '
       'Sayılar "Tüm Ürünler" sayfasından formülle hesaplanır.' % (len(satir), TARIH), 6)
for c, w in zip('ABCDEF', (34, 14, 12, 62, 4, 4)):
    oz.column_dimensions[c].width = w


def blok(r0, ad, sat):
    oz.cell(r0, 1, ad).font = Font(name=F, size=12, bold=True, color=LACI)
    oz.cell(r0, 1).border = Border(bottom=Side(style='medium', color=LACI))
    for j, h in enumerate(('Durum', 'Ürün sayısı', 'Oran', 'Açıklama'), 1):
        c = oz.cell(r0 + 1, j, h)
        c.font = Font(name=F, size=10, bold=True, color=BEYAZ)
        c.fill = PatternFill('solid', fgColor=LACI)
        c.alignment = Alignment(vertical='center')
        c.border = CER
    for i, (et, form, acik, renk) in enumerate(sat, r0 + 2):
        oz.cell(i, 1, et)
        oz.cell(i, 2, form).number_format = '#,##0'
        oz.cell(i, 3, '=IFERROR(B%d/$B$6,0)' % i).number_format = '0.0%'
        oz.cell(i, 4, acik)
        for j in range(1, 5):
            c = oz.cell(i, j)
            c.font = Font(name=F, size=10, bold=j == 1)
            c.alignment = Alignment(vertical='center', wrap_text=j == 4)
            c.border = CER
            if renk:
                c.fill = PatternFill('solid', fgColor=renk)
        oz.row_dimensions[i].height = 30
    return r0 + 2 + len(sat)


TU = "'Tüm Ürünler'"
NS = len(satir) + 4
D = lambda dur: '=COUNTIF(%s!$E$5:$E$%d,"%s")' % (TU, NS, dur)
_c = collections.Counter(d['Durum'] for d in satir)
oz.merge_cells('A4:D4')
_adh = sum(1 for d in satir if d['Durum'] == 'Fotoğraf hazır' and d['Yeni adı'])
_kop = sum(1 for d in satir if d['Durum'] == 'Fotoğraf hazır' and d['Not'].startswith('Kopya kayıt'))
oz['A4'] = ('KISACA:  Uygulamadaki %d ürünün %d tanesinin güncel fotoğrafı hazır (%d tanesinin adı değişmiş, yeni adıyla bulundu; '
            '%d kopya kayıt asıl kayıtla birleştirildi, asıl kaydın fotoğrafını kullanıyor). '
            'Sizden beklenenler: %d ürün için hangi ürün olduğu kararı ("Onayınızı bekliyor"); '
            '%d üretimden kalkmış ürün için "uygulamada kalsın mı" kararı; %d kopya kaydın asıl kaydı da henüz bekliyor. '
            'Bilginize: %d ürünün adı değişti (yeni adıyla fotoğraf aranıyor), %d ürün Türkiye\'de satılmıyor (yalnız yurt dışında), '
            '%d ürünün kurala uyan fotoğrafını aramaya devam ediyoruz, %d ürün henüz doğrulanmadı. '
            'Eski ve yeni adlar "Adı Değişenler" sayfasında. Ayrıntılar "Bekleyenler" sayfasında gruplar halinde; '
            'grubun solundaki + işaretine tıklayınca ürünler açılır. '
            'YENİ: Şeyma\'nın listesindeki markalardan uygulamada olmayan %d Türkiye ürünü bulundu, %d tanesinin fotoğrafı hazır '
            '("Yeni Ürünler" sayfası). Şeyma\'nın kuralına göre uygulamadaki %d ürün kapsam dışı (misel su, kağıt maske, akne), '
            '%d ürün sınırda ("Kapsam Dışı" sayfası). Fotoğrafı olup kullanılmayacak %d ürünün fotoğrafı teslim setinden '
            'ayrıldı (kapsam-disi-fotograflar); "Fotoğraf hazır" sayısı yalnız kullanılabilir ürünleri gösterir.') % (
    len(satir), _c['Fotoğraf hazır'], _adh, _kop, _c['Onayınızı bekliyor'], _c['Üretimden kalktı'], _c['Kopya kayıt'],
    _c['Adı değişti'], _c["Türkiye'de satılmıyor"], _c['Uygun fotoğraf yok'], _c['Doğrulanmadı'],
    sum(1 for y in yeni if y['Durum'] != 'Elendi'), sum(1 for y in yeni if y['Durum'] == 'Fotoğraf hazır'),
    sum(1 for d in satir if d['Şeyma kuralı'].endswith('kapsam dışı')), sum(1 for d in satir if 'sınırda' in d['Şeyma kuralı']),
    sum(1 for d in satir if d['Alt neden'] == 'Fotoğrafı var, ayrıldı'))
oz['A4'].font = Font(name=F, size=11, bold=True, color='1F3864')
oz['A4'].fill = PatternFill('solid', fgColor='DDEBF7')
oz['A4'].alignment = Alignment(wrap_text=True, vertical='center', indent=1)
oz['A4'].border = Border(left=Side(style='thick', color=LACI))
oz.row_dimensions[4].height = 150
oz['A6'] = 'Uygulamadaki toplam ürün'
oz['B6'] = '=COUNTA(%s!$A$5:$A$%d)' % (TU, NS)
oz['A6'].font = Font(name=F, size=11, bold=True)
oz['B6'].font = Font(name=F, size=14, bold=True, color=LACI)
oz['B6'].number_format = '#,##0'
oz['D6'] = 'Her ürün aşağıdaki durumlardan tam olarak birindedir.'
oz['D6'].font = Font(name=F, size=10, italic=True, color='595959')
_dg = [('Fotoğraf hazır', D('Fotoğraf hazır'), 'Güncel raf fotoğrafı bulundu, kontrol edildi, teslim klasöründe',
         RENK['Fotoğraf hazır'][0])]
_dg += [(GRUP[g][0], D(GRUP[g][0]), GRUP[g][1], RENK[GRUP[g][0]][0]) for g in '1243567']
_dg += [('Kapsam dışı', D('Kapsam dışı'), 'Şeyma kuralına göre sisteme alınmıyor (akne, makyaj temizleme suyu, kağıt maske); '
         'fotoğrafı ana setten ayrıldı (kapsam-disi-fotograflar)', RENK['Kapsam dışı'][0])]
_dg += [('Takipte değil', D('Takipte değil'), 'Hiçbir listede olmayan ürün (0 olmalı)', RENK['Takipte değil'][0])]
r = blok(8, 'Durumlara göre dağılım', _dg + [('Toplam (kontrol)', '=SUM(B10:B%d)' % (9 + len(_dg)), 'Üstteki toplamla aynı olmalı', GRI)])
r = blok(r + 1, '"Uygun fotoğraf yok" ayrıntısı', [
    (v, '=COUNTIFS(%s!$E$5:$E$%d,"Uygun fotoğraf yok",%s!$F$5:$F$%d,"%s")' % (TU, NS, TU, NS, v), a, None) for v, a in (
        ('Kutulu', 'Bulunan fotoğraflarda ürün kutusuyla birlikte ya da yalnız kutu'),
        ('Süslü / rozetli', 'Ürünün arkasında süsleme, doku, rozet ya da mağaza etiketi var'),
        ('Küçük / bulanık', 'Fotoğraf çok küçük, ürün üzerindeki yazılar okunmuyor'),
        ('Zemin / kenar sorunu', 'Renkli zemin; beyaza çevirince ürünün kenarları bozuluyor'),
        ('Diğer kalite sorunu', 'Eğik / gölgeli çekim, yanlış etiket vb.'),
        ('Site erişimi engelli', 'Markanın sitesi otomatik erişime kapalı'))])
r = blok(r + 1, 'Bekleyenler Tümü listesiyle karşılaştırma', [
    ('Bekleyen ürünler (bu rapor)', '=COUNTIF(%s!$L$5:$L$%d,"Evet")' % (TU, NS),
     'Fotoğrafı hazır olmayan uygulama ürünlerinin hepsi _BEKLEYENLER_TUMU.csv içinde nedeniyle var', None),
    ('Listede olup uygulamada olmayan', len(bt_disi),
     'Bekleyenler listesinde var ama 18 Ekim dökümünde yok (ayrıntı: "Uygulamada Olmayanlar")', None)])
oz.cell(r - 1, 2).font = Font(name=F, size=10, color='0000FF')
oz.cell(r - 1, 2).comment = None

# marka tablosu (ayri sayfa: Ozet'in genis aciklama sutununu paylasmasin)
mz = wb.create_sheet('Marka Özeti')
mz.sheet_view.showGridLines = False
baslik(mz, 'Markalara Göre Durum', 'Her markada uygulamadaki ürün sayısı ve durumlara dağılımı. Hazır oranı %90 ve üstü yeşil, %50 altı kırmızı.', 11)
oz.cell(r + 1, 1, 'Markalara göre dağılım için "Marka Özeti" sayfasına bakınız.').font = Font(name=F, size=10, italic=True, color='595959')
oz, r = mz, 3
r += 1
r += 1
MDUR = [(3, 'Fotoğraf hazır'), (5, 'Onayınızı bekliyor'), (6, 'Kopya kayıt'), (7, 'Adı değişti'), (8, 'Üretimden kalktı'),
        (9, "Türkiye'de satılmıyor"), (10, 'Doğrulanmadı'), (11, 'Uygun fotoğraf yok'), (12, 'Kapsam dışı')]
mbas = ('Marka', 'Toplam', 'Hazır', 'Hazır oranı', 'Onay', 'Kopya', 'Adı değişti', 'Üretimden kalktı',
        "TR'de satılmıyor", 'Doğrulanmadı', 'Uygun foto yok', 'Kapsam dışı')
NM = len(mbas)
for j, h in enumerate(mbas, 1):
    c = oz.cell(r, j, h)
    c.font = Font(name=F, size=10, bold=True, color=BEYAZ)
    c.fill = PatternFill('solid', fgColor=LACI)
    c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    c.border = CER
oz.row_dimensions[r].height = 30
for c, w in zip('ABCDEFGHIJKL', (26, 10, 10, 11, 10, 10, 11, 12, 13, 13, 12, 11)):
    oz.column_dimensions[c].width = w
m0 = r + 1
for i, m in enumerate(sorted({d['Marka'] for d in satir}, key=str.lower), m0):
    oz.cell(i, 1, m)
    oz.cell(i, 2, '=COUNTIF(%s!$B$5:$B$%d,A%d)' % (TU, NS, i))
    for j, dur in MDUR:
        oz.cell(i, j, '=COUNTIFS(%s!$B$5:$B$%d,$A%d,%s!$E$5:$E$%d,"%s")' % (TU, NS, i, TU, NS, dur))
    oz.cell(i, 4, '=IFERROR(C%d/B%d,0)' % (i, i)).number_format = '0%'
    for j in range(1, NM + 1):
        c = oz.cell(i, j)
        c.font = Font(name=F, size=10, bold=j == 1)
        c.border = CER
        c.alignment = Alignment(horizontal='left' if j == 1 else 'center')
        if (i - m0) % 2:
            c.fill = PatternFill('solid', fgColor=GRI)
m1 = i
oz.conditional_formatting.add('D%d:D%d' % (m0, m1), FormulaRule(formula=['D%d>=0.9' % m0], font=Font(color='375623', bold=True)))
oz.conditional_formatting.add('D%d:D%d' % (m0, m1), FormulaRule(formula=['D%d<0.5' % m0], font=Font(color='9C0006', bold=True)))
oz.cell(m1 + 1, 1, 'Toplam').font = Font(name=F, size=10, bold=True)
for j in [2] + [j for j, _ in MDUR]:
    L = get_column_letter(j)
    oz.cell(m1 + 1, j, '=SUM(%s%d:%s%d)' % (L, m0, L, m1))
oz.cell(m1 + 1, 4, '=IFERROR(C%d/B%d,0)' % (m1 + 1, m1 + 1)).number_format = '0%'
for j in range(1, NM + 1):
    c = oz.cell(m1 + 1, j)
    c.font = Font(name=F, size=10, bold=True)
    c.fill = PatternFill('solid', fgColor='D9E1F2')
    c.border = CER
    c.alignment = Alignment(horizontal='left' if j == 1 else 'center')

mz.freeze_panes = 'B5'
oz = wb['Özet']
# ---------- 2. Tum urunler ----------
ws = wb.create_sheet('Tüm Ürünler')
ws.sheet_view.showGridLines = False
bas = ['No', 'Marka', 'Ürün adı', 'Kategori', 'Durum', 'Alt neden', 'Neden (ayrıntı)', 'Ne gerekiyor',
       'Fotoğraf dosyası', 'Fotoğraf kaynağı', 'Raftaki adı', 'Bekleyenler listesinde', 'Ürün kimliği', 'Yeni adı', 'Şeyma kuralı', 'Türkiye pazarı']
baslik(ws, 'Tüm Ürünler — %d ürün' % len(satir),
       'Uygulamadaki her ürün tek satır. Durum sütunu renklidir; başlıklardaki oklarla süzebilir, sıralayabilirsiniz.', len(bas))
satir.sort(key=lambda d: (d['Marka'].lower(), d['Ürün adı'].lower()))
tablo(ws, bas, satir, 4, 'TumUrunler',
      {'No': 7, 'Marka': 16, 'Ürün adı': 46, 'Kategori': 13, 'Durum': 19, 'Alt neden': 17, 'Neden (ayrıntı)': 60,
       'Ne gerekiyor': 30, 'Fotoğraf dosyası': 44, 'Fotoğraf kaynağı': 22, 'Raftaki adı': 44, 'Bekleyenler listesinde': 13,
       'Ürün kimliği': 26, 'Yeni adı': 40, 'Şeyma kuralı': 34, 'Türkiye pazarı': 20}, sar=('Ürün adı', 'Neden (ayrıntı)', 'Ne gerekiyor', 'Raftaki adı', 'Yeni adı'),
      durum_sut='Durum')
ws.freeze_panes = 'D5'

# ---------- 3-4. gruplu sayfalar ----------
def gruplu(ws, bas, gruplar, gen, sar=()):
    """gruplar: [(baslik, aciklama, renk, satirlar, alt)]; alt: None ya da [(alt baslik, satirlar)].
    Grup basligi her zaman gorunur; urun satirlari Excel ana hat (outline) grubu olarak kapali gelir."""
    ws.sheet_properties.outlinePr.summaryBelow = False
    for j, h in enumerate(bas, 1):
        c = ws.cell(4, j, h)
        c.font = Font(name=F, size=10, bold=True, color=BEYAZ)
        c.fill = PatternFill('solid', fgColor=LACI)
        c.alignment = Alignment(vertical='center', wrap_text=True)
        c.border = CER
        ws.column_dimensions[get_column_letter(j)].width = gen.get(h, 14)
    ws.row_dimensions[4].height = 30
    ws.freeze_panes = 'A5'
    r = 5
    n = len(bas)

    def bas_satir(r, metin, renk, boy, seviye):
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=n)
        c = ws.cell(r, 1, metin)
        c.font = Font(name=F, size=boy, bold=True, color=LACI if not seviye else '000000')
        c.fill = PatternFill('solid', fgColor=renk)
        c.alignment = Alignment(vertical='center', indent=seviye * 2 + 1)
        for j in range(1, n + 1):
            ws.cell(r, j).border = Border(top=Side(style='medium' if not seviye else 'thin',
                                                   color=LACI if not seviye else 'BFBFBF'))
        ws.row_dimensions[r].height = 30 if not seviye else 20
        if seviye:
            ws.row_dimensions[r].outline_level = 1

    def urun(r, d, seviye, renk):
        for j, h in enumerate(bas, 1):
            c = ws.cell(r, j, d.get(h, ''))
            c.font = Font(name=F, size=10)
            c.alignment = Alignment(vertical='top', wrap_text=h in sar)
            c.border = CER
            if h == 'Durum' and renk:
                c.fill = PatternFill('solid', fgColor=renk)
        ws.row_dimensions[r].outline_level = seviye

    for bslk, acik, renk, sat, alt in gruplar:
        bas_satir(r, '%s  —  %d ürün%s' % (bslk, len(sat), ('      ' + acik) if acik else ''), renk, 12, 0)
        r += 1
        if alt:
            for ab, asat in alt:
                bas_satir(r, '%s  (%d)' % (ab or '-', len(asat)), 'F2F2F2', 10, 1)
                r += 1
                for d in asat:
                    urun(r, d, 2, renk)
                    r += 1
        else:
            for d in sat:
                urun(r, d, 1, renk)
                r += 1
        r += 1   # gruplar arasi bosluk
    return r


es = [d for d in satir if d['Durum'] == 'Fotoğraf hazır']
ws = wb.create_sheet('Fotoğrafı Hazır')
ws.sheet_view.showGridLines = False
b2 = ['No', 'Marka', 'Ürün adı', 'Raftaki adı', 'Fotoğraf dosyası', 'Fotoğraf kaynağı', 'Not', 'Ürün kimliği']
baslik(ws, 'Fotoğrafı Hazır Ürünler — %d ürün' % len(es),
       'Markalara göre gruplu. Bir markanın ürünlerini görmek için solundaki + işaretine tıklayın '
       '(hepsini açmak için sol üstteki 2 düğmesi). Fotoğraf dosyası Şeyma zip\'indeki yol ile aynıdır.', len(b2))
mg = collections.defaultdict(list)
for d in es:
    mg[d['Marka']].append(d)
gruplu(ws, b2, [(m, '', RENK['Fotoğraf hazır'][0], mg[m], None) for m in sorted(mg, key=str.lower)],
       {'No': 7, 'Marka': 16, 'Ürün adı': 46, 'Raftaki adı': 50, 'Fotoğraf dosyası': 50, 'Fotoğraf kaynağı': 24,
        'Not': 46, 'Ürün kimliği': 26}, sar=('Ürün adı', 'Raftaki adı', 'Fotoğraf dosyası', 'Not'))

bk = [d for d in satir if d['Durum'] != 'Fotoğraf hazır']
ws = wb.create_sheet('Bekleyenler')
ws.sheet_view.showGridLines = False
b3 = ['No', 'Marka', 'Ürün adı', 'Yeni adı', 'Durum', 'Alt neden', 'Neden (ayrıntı)', 'Ne gerekiyor', 'Ürün kimliği']
baslik(ws, 'Fotoğrafı Hazır Olmayanlar — %d ürün' % len(bk),
       'Nedenlerine göre gruplu. Grubun solundaki + işaretine tıklayınca ürünler açılır '
       '(hepsini açmak için sol üstteki 3 düğmesi). "Yeni adı" yalnız adı değişen ya da Türkiye karşılığı önerilen ürünlerde doludur.', len(b3))


def by(lst, anahtar):
    g = collections.defaultdict(list)
    for d in lst:
        g[d[anahtar]].append(d)
    return [(k, sorted(g[k], key=lambda d: (d['Marka'].lower(), d['Ürün adı'].lower()))) for k in sorted(g, key=str.lower)]


def dur(x):
    return [d for d in bk if d['Durum'] == x]


gruplar = [
    ('1) ONAYINIZI BEKLİYOR', 'Ne yapmalısınız: kayıttan hangi ürün / ton / çeşit kastedildiğini seçin.',
     RENK['Onayınızı bekliyor'][0], dur('Onayınızı bekliyor'), by(dur('Onayınızı bekliyor'), 'Marka')),
    ('2) ÜRETİMDEN KALKTI / SATIŞI DURDURULDU', 'Ne yapmalısınız: bu ürünler uygulamada kalsın mı, kaldırılsın mı karar verin.',
     RENK['Üretimden kalktı'][0], dur('Üretimden kalktı'), by(dur('Üretimden kalktı'), 'Marka')),
    ('3) KOPYA KAYIT', 'Bilginize: asıl kaydın da fotoğrafı henüz yok; bulununca bu kayda da verilecek. Uygulamada birleştirilebilir.',
     RENK['Kopya kayıt'][0], dur('Kopya kayıt'), by(dur('Kopya kayıt'), 'Marka')),
    ('4) ADI DEĞİŞTİ', 'Bilginize: yeni adı "Yeni adı" sütununda; yeni adıyla kurala uyan fotoğrafı aramaya devam ediyoruz.',
     RENK['Adı değişti'][0], dur('Adı değişti'), by(dur('Adı değişti'), 'Marka')),
    ("5) TÜRKİYE'DE SATILMIYOR (YALNIZ YURT DIŞINDA)", 'Bilginize: ürün başka ülkelerde satılıyor; uygulamada kalsın mı size kalmış.',
     RENK["Türkiye'de satılmıyor"][0], dur("Türkiye'de satılmıyor"), by(dur("Türkiye'de satılmıyor"), 'Marka')),
    ('6) UYGUN FOTOĞRAF YOK', 'Sizden bir şey beklenmiyor: ürün satışta, kurala uyan fotoğrafı aramaya devam ediyoruz.',
     RENK['Uygun fotoğraf yok'][0], dur('Uygun fotoğraf yok'), by(dur('Uygun fotoğraf yok'), 'Alt neden')),
    ('7) HENÜZ DOĞRULANMADI', "Türkiye'de bulunamadı; üretimden mi kalktı, yurt dışında mı satılıyor kesinleşmedi.",
     RENK['Doğrulanmadı'][0], dur('Doğrulanmadı'), by(dur('Doğrulanmadı'), 'Marka')),
]
gruplar.insert(0, ('0) KAPSAM DIŞI (ŞEYMA KURALI)', 'Uygulamadan çıkarılabilir: akne, makyaj temizleme suyu / misel su, kağıt maske. '
                   'Fotoğrafları teslim setine girmez (kapsam-disi-fotograflar klasöründe).',
                   RENK['Kapsam dışı'][0], dur('Kapsam dışı'), by(dur('Kapsam dışı'), 'Neden (ayrıntı)')))
if dur('Takipte değil'):
    gruplar.append(('8) TAKİPTE DEĞİL', '', RENK['Takipte değil'][0], dur('Takipte değil'), None))
gruplu(ws, b3, [g for g in gruplar if g[3]], {'No': 7, 'Marka': 16, 'Ürün adı': 44, 'Yeni adı': 34, 'Durum': 19, 'Alt neden': 18,
                         'Neden (ayrıntı)': 70, 'Ne gerekiyor': 32, 'Ürün kimliği': 26},
       sar=('Ürün adı', 'Yeni adı', 'Neden (ayrıntı)', 'Ne gerekiyor'))

# ---------- Adi degisenler ----------
ws = wb.create_sheet('Adı Değişenler')
ws.sheet_view.showGridLines = False
b5 = ['Marka', 'Uygulamadaki (eski) ad', 'Bugünkü (yeni) adı', 'Fotoğraf', 'Not / kaynak', 'Ürün kimliği']
ad = []
for d in satir:
    k = d['Ürün kimliği']
    if d['Durum'] == 'Fotoğraf hazır' and k in ADI:
        ad.append({'Marka': d['Marka'], 'Uygulamadaki (eski) ad': d['Ürün adı'], 'Bugünkü (yeni) adı': ADI[k]['yeni_ad'],
                   'Fotoğraf': 'Hazır (yeni adıyla)', 'Not / kaynak': '%s. Dosya: %s' % (ADI[k]['kaynak'], d['Fotoğraf dosyası']),
                   'Ürün kimliği': k})
    elif d['Durum'] == 'Adı değişti':
        ad.append({'Marka': d['Marka'], 'Uygulamadaki (eski) ad': d['Ürün adı'], 'Bugünkü (yeni) adı': d['Yeni adı'],
                   'Fotoğraf': 'Aranıyor', 'Not / kaynak': d['Neden (ayrıntı)'], 'Ürün kimliği': k})
ad.sort(key=lambda d: (d['Fotoğraf'] != 'Hazır (yeni adıyla)', d['Marka'].lower(), d['Uygulamadaki (eski) ad'].lower()))
baslik(ws, 'Adı Değişen Ürünler — %d ürün' % len(ad),
       'Uygulamadaki adıyla artık satılmayan ama yeni adıyla rafta olan ürünler (Google AI Modu ile bulundu, mağazalarda ve '
       'resmi sitelerde doğrulandı). Fotoğrafı hazır olanlar yeni adlı ambalajın fotoğrafıdır; dosya adı uygulamadaki adla aynıdır.', len(b5))
tablo(ws, b5, ad, 4, 'AdiDegisen', {'Marka': 16, 'Uygulamadaki (eski) ad': 44, 'Bugünkü (yeni) adı': 50, 'Fotoğraf': 20,
                                    'Not / kaynak': 80, 'Ürün kimliği': 26},
      sar=('Uygulamadaki (eski) ad', 'Bugünkü (yeni) adı', 'Not / kaynak'))
for i, d in enumerate(ad, 5):
    ws.cell(i, 4).fill = PatternFill('solid', fgColor=RENK['Fotoğraf hazır' if d['Fotoğraf'].startswith('Hazır') else 'Adı değişti'][0])

# ---------- Yeni urunler ----------
ws = wb.create_sheet('Yeni Ürünler')
ws.sheet_view.showGridLines = False
b6 = ['Marka', 'Ürün adı', 'Tür', 'Durum', 'Not / neden', 'Raftaki adı (Türkiye)', 'Satıldığı yerler', 'Fotoğraf kaynağı', 'Fotoğraf dosyası']
baslik(ws, 'Yeni Ürünler — %d ürün (uygulamada yok, Türkiye\'de satılıyor)' % sum(1 for y in yeni if y['Durum'] != 'Elendi'),
       'Şeyma\'nın verdiği markaların Türkiye\'de satılan yüz bakım ürünleri; uygulamada zaten olanlar ve kopyalar çıkarıldı. '
       'Fotoğraflar zip\'te "YENİ ÜRÜNLER" klasöründe. Grubun solundaki + ile açılır.', len(b6))
YR = {'Fotoğraf hazır': RENK['Fotoğraf hazır'][0], 'Fotoğraf bekliyor': RENK['Uygun fotoğraf yok'][0], 'Elendi': RENK['Üretimden kalktı'][0]}
def ym(x):
    return [y for y in yeni if y['Durum'] == x]
gruplu(ws, b6, [g for g in [
    ('1) FOTOĞRAFI HAZIR', 'Uygulamaya eklenebilir.', YR['Fotoğraf hazır'], ym('Fotoğraf hazır'), by(ym('Fotoğraf hazır'), 'Marka')),
    ('2) FOTOĞRAF BEKLİYOR', 'Ürün satışta; kurala uyan fotoğraf bulunamadı (nedeni "Not" sütununda).', YR['Fotoğraf bekliyor'],
     ym('Fotoğraf bekliyor'), by(ym('Fotoğraf bekliyor'), 'Marka')),
    ('3) ELENDİ', 'Kapsam dışı (misel su, kağıt maske, akne, yüz bakımı değil) ya da satıştan kalkmış.', YR['Elendi'], ym('Elendi'),
     by(ym('Elendi'), 'Marka'))] if g[3]],
       {'Marka': 14, 'Ürün adı': 46, 'Tür': 13, 'Durum': 16, 'Not / neden': 50, 'Raftaki adı (Türkiye)': 44,
        'Satıldığı yerler': 26, 'Fotoğraf kaynağı': 22, 'Fotoğraf dosyası': 46},
       sar=('Ürün adı', 'Not / neden', 'Raftaki adı (Türkiye)', 'Fotoğraf dosyası'))

# ---------- Kapsam disi (Şeyma kurali) ----------
ws = wb.create_sheet('Kapsam Dışı')
ws.sheet_view.showGridLines = False
b7 = ['No', 'Marka', 'Ürün adı', 'Şeyma kuralı', 'Durum', 'Raftaki adı', 'Fotoğraf kaynağı', 'Ürün kimliği']
kd = [d for d in satir if d['Şeyma kuralı']]
trk = [dict(d, **{'Şeyma kuralı': d['Türkiye pazarı'], 'Raftaki adı': d.get('TR notu', '')}) for d in satir
       if d['Türkiye pazarı'] in TRYOK and not d['Şeyma kuralı']]
baslik(ws, 'Şeyma\'nın Kuralına Göre Kapsam Dışı — %d ürün' % (len(kd) + len(trk)),
       'Makyaj temizleme suyu / misel su, kağıt (sheet) maske ve akne ürünleri sisteme alınmıyor. "Kapsam dışı" olanlar uygulamadan '
       'çıkarılabilir; "sınırda" olanlar (akneye eğilimli cilt için temizleyici, BHA/salisilik, misel jel/yağ vb.) sizin kararınız. '
       '3. grup: fotoğrafı yurt dışı siteden alınan ve Türkiye mağazalarında (Gratis, Watsons, Rossmann, eczaneler, Korendy, Trendyol) '
       'bulunamayan ürünler — "Türkiye pazarı" kuralına göre elenebilir.', len(b7))
def kdx(x):
    return [d for d in kd if d['Şeyma kuralı'].endswith(x)]
gruplu(ws, b7, [g for g in [
    ('1) KAPSAM DIŞI — uygulamadan çıkarılabilir', '', RENK['Üretimden kalktı'][0], kdx('kapsam dışı'), by(kdx('kapsam dışı'), 'Şeyma kuralı')),
    ('2) SINIRDA — karar sizin', '', RENK['Onayınızı bekliyor'][0], kdx('sınırda (karar)'), by(kdx('sınırda (karar)'), 'Şeyma kuralı')),
    ('3) TÜRKİYE PAZARI — fotoğrafı hazır ama Türkiye\'de bulunamadı / kalkmış / doğrulanamadı (Google AI Modu + mağaza kontrolü; '
     'nedeni "Raftaki adı" sütununda)', '', RENK["Türkiye'de satılmıyor"][0], trk, by(trk, 'Şeyma kuralı'))] if g[3]],
       {'No': 7, 'Marka': 16, 'Ürün adı': 46, 'Şeyma kuralı': 40, 'Durum': 19, 'Raftaki adı': 46, 'Fotoğraf kaynağı': 22, 'Ürün kimliği': 26},
       sar=('Ürün adı', 'Raftaki adı'))

# ---------- 5. Uygulamada olmayanlar ----------
ws = wb.create_sheet('Uygulamada Olmayanlar')
ws.sheet_view.showGridLines = False
b4 = ['Marka', 'Ürün adı', 'Bizdeki durum', 'Not', 'Ürün kimliği']
uo = []
for r_ in fazla:
    k = r_['Ürün kimliği']
    if k in TES:
        dur, nt = 'Fotoğrafı hazır', TES[k]['Dosya']
    elif k in BT:
        dur, nt = GRUP[BT[k]['Grup'][0]][0], BT[k]['Neden']
    else:
        dur, nt = '-', ''
    uo.append({'Marka': r_['Marka'], 'Ürün adı': r_['Uygulamadaki ad'], 'Bizdeki durum': dur, 'Not': nt, 'Ürün kimliği': k})
uo.sort(key=lambda d: (d['Marka'].lower(), d['Ürün adı'].lower()))
baslik(ws, 'Uygulamada Olmayanlar — %d ürün' % len(uo),
       'Bizim çalışma listemizde var ama uygulamanın 18 Ekim dökümünde yok: silinmiş ya da adı değiştirilmiş olabilir. '
       'Fotoğrafı hazır olanlar da Şeyma zip\'inde duruyor.', len(b4))
tablo(ws, b4, uo, 4, 'Olmayan', {'Marka': 16, 'Ürün adı': 50, 'Bizdeki durum': 19, 'Not': 70, 'Ürün kimliği': 26},
      sar=('Ürün adı', 'Not'))

# ---------- 6. Aciklamalar ----------
ws = wb.create_sheet('Açıklamalar')
ws.sheet_view.showGridLines = False
baslik(ws, 'Durumlar ve Kurallar', 'Raporun nasıl okunacağı', 2)
ws.column_dimensions['A'].width = 26
ws.column_dimensions['B'].width = 100
ac = [('Fotoğraf hazır', 'Ürünün bugün rafta satılan halinin fotoğrafı bulundu. Öncelik Türkiye kaynakları (markanın Türkiye sitesi, '
       'Gratis, Watsons, Rossmann, eczaneler, Korendy, Trendyol marka mağazası); Türkiye\'de satılmayanlar için o ülkenin resmi sitesi.')]
ac += [(GRUP[g][0], GRUP[g][1]) for g in '1243567']
ac += [('Takipte değil', 'Hiçbir listede olmayan ürün. Bu raporda 0 olmalıdır.'),
       ('Fotoğraf kuralı', 'Yalnız ürünün kendisi; kutu, süs, rozet, mağaza etiketi yok; ürün kesilmemiş; yazılar okunur; saf beyaz zemin; '
        'ürün düz duruyor, eğik çekim ve sert gölge yok. Kurala uymayan fotoğraf teslim edilmez, "Uygun fotoğraf yok" olarak bekler.'),
       ('Satış durumu nasıl bulundu', 'Türkiye mağazalarında ve resmi sitelerde bulunamayan ürünler Google AI Modu ile marka marka sorgulandı. '
        'AI\'nın "satışta" ya da "adı değişti" dediği her ürün Trendyol, Korendy, Gratis, Watsons, eczaneler ve markanın resmi '
        'sitesinde tek tek arandı; bulunamayanlar "Türkiye\'de satılmıyor" ya da "Üretimden kalktı" sayıldı (Ekim 2026).'),
       ('Eşleştirme', 'Uygulamadaki ürün ile çalışma listesi marka + ürün adı birebir eşleştirildi (büyük/küçük harf ve boşluk farkı yok sayıldı). '
        'Uygulamada olup listede olmayan 6 ürün listeye eklenip arandı.'),
       ('Dosyalar', 'Hepsi masaüstündeki GlowGuide_Rapor klasöründe: 1) bu rapor, 2) fotoğrafı hazır ürünlerin adları (md), '
        '3) şeymaürünfotolar.zip (marka klasörleri, dosya adı = ürün adı; içinde bu raporun bir kopyası da var), '
        'Kaynak klasöründe uygulamadan çekilen ürün listesi.')]
for i, (a, b) in enumerate(ac, 4):
    ws.cell(i, 1, a).font = Font(name=F, size=10, bold=True)
    ws.cell(i, 2, b).font = Font(name=F, size=10)
    ws.cell(i, 2).alignment = Alignment(wrap_text=True, vertical='top')
    ws.cell(i, 1).alignment = Alignment(vertical='top')
    if a in RENK:
        ws.cell(i, 1).fill = PatternFill('solid', fgColor=RENK[a][0])
    for j in (1, 2):
        ws.cell(i, j).border = CER
    ws.row_dimensions[i].height = 44

for s in wb.worksheets:
    s.sheet_properties.tabColor = {'Özet': LACI, 'Marka Özeti': '203864', 'Tüm Ürünler': '2F5597', 'Fotoğrafı Hazır': '548235',
                                   'Bekleyenler': 'C55A11', 'Adı Değişenler': '7030A0', 'Yeni Ürünler': '00B050', 'Kapsam Dışı': 'C00000', 'Uygulamada Olmayanlar': '7F7F7F', 'Açıklamalar': 'BF9000'}[s.title]
    s.page_setup.orientation = 'landscape'
    s.page_setup.fitToWidth = 1
    s.page_setup.fitToHeight = 0
    s.sheet_properties.pageSetUpPr.fitToPage = True
    s.print_title_rows = '4:4' if s.title not in ('Özet', 'Açıklamalar', 'Marka Özeti') else None
wb.calculation.fullCalcOnLoad = True
wb.save(os.path.join(MASA, '1_GlowGuide_Fotograf_Raporu.xlsx'))

# ---------- eslesenler md ----------
md = ['# GlowGuide — Fotoğrafı Hazır Ürünler', '',
      'Uygulamanın 18 Ekim 2026 ürün dökümüyle eşleşen ve güncel raf fotoğrafı hazır olan ürünler. Rapor tarihi: %s.' % TARIH, '',
      '- Uygulamadaki toplam ürün: **%d**' % len(satir), '- Fotoğrafı hazır: **%d**' % len(es),
      '- Fotoğrafı hazır olmayan: **%d** (nedenleri Excel raporunda, "Bekleyenler" sayfasında)' % len(bk), '']
gr = collections.defaultdict(list)
for d in es:
    gr[d['Marka']].append(d)
md += ['## İçindekiler', ''] + ['- %s (%d)' % (m, len(gr[m])) for m in sorted(gr, key=str.lower)] + ['']
for m in sorted(gr, key=str.lower):
    md += ['## %s (%d)' % (m, len(gr[m])), '', '| No | Ürün adı | Fotoğraf dosyası |', '|---:|---|---|']
    for d in gr[m]:
        md.append('| %d | %s | %s |' % (d['No'], d['Ürün adı'].replace('|', '\\|'), d['Fotoğraf dosyası'].replace('|', '\\|')))
    md.append('')
io.open(os.path.join(MASA, '2_Fotografi_Hazir_Urunler.md'), 'w', encoding='utf-8').write('\n'.join(md))

c = collections.Counter(d['Durum'] for d in satir)
print('urun', len(satir), dict(c), '| alt', dict(collections.Counter(d['Alt neden'] for d in satir if d['Alt neden'])),
      '| uygulamada olmayan', len(uo), '| BT disi', len(bt_disi))
