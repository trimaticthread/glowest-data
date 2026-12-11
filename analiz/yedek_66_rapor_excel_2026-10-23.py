# -*- coding: utf-8 -*-
"""Uygulamadaki urun listesi ile fotograf calismasinin karsilastirma raporu (Excel + eslesenler md).

    python analiz/66_rapor_excel.py
Girdi : analiz/guncel/_sistem_karsilastirma.csv (64_sistem_karsilastir.py), guncel-fotograflar/_BEKLEYENLER_TUMU.csv,
        guncel-fotograflar/*/_liste.csv, analiz/guncel/_sistem_liste.json
Cikti : Masaustu/GlowGuide_Rapor/1_GlowGuide_Fotograf_Raporu.xlsx, 2_Fotografi_Hazir_Urunler.md
        (zip ve klasor duzeni: analiz/67_teslim_paketi.py)
"""
import io, csv, glob, os, json, datetime, collections
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.formatting.rule import FormulaRule

MASA = r'C:/Users/Trimatic/Desktop/GlowGuide_Rapor'
os.makedirs(MASA, exist_ok=True)
TARIH = datetime.date.today().strftime('%d.%m.%Y')

# ---------- veri ----------
K = list(csv.DictReader(io.open('analiz/guncel/_sistem_karsilastirma.csv', encoding='utf-8-sig')))
KAT = {s['no']: s['kat'] for s in json.load(open('analiz/guncel/_sistem_liste.json', encoding='utf-8'))}
TES = {}
for f in glob.glob('guncel-fotograflar/*/_liste.csv'):
    for r in csv.DictReader(io.open(f, encoding='utf-8-sig')):
        TES[r['Urun kimligi']] = r
BT = {r['Ürün kimliği']: r for r in csv.DictReader(io.open('guncel-fotograflar/_BEKLEYENLER_TUMU.csv', encoding='utf-8-sig'))}

GRUP = {   # _BEKLEYENLER_TUMU grup basligi -> (rapordaki durum, kisa aciklama)
    '1': ('Onayınızı bekliyor', 'Kayıttan hangi ürün / ton / çeşit kastedildiği anlaşılmıyor; sizin seçmeniz gerekiyor'),
    '2': ('Kopya kayıt', 'Aynı ürün uygulamada iki kez var; fotoğraf asıl kayıtta, bu kayıt birleştirilebilir'),
    '3': ('Satışta değil', "Türkiye'de ve markanın resmi sitelerinde artık yok; uygulamada tutulup tutulmayacağı size kalmış"),
    '4': ('Uygun fotoğraf yok', 'Ürün satılıyor ama kurala uyan (tek ürün, beyaz zemin, net, süssüz, kutusuz) fotoğrafı bulunamadı'),
}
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
         'Raftaki adı': '', 'Bekleyenler listesinde': '', 'Ürün kimliği': k}
    if k in TES:
        t = TES[k]
        d.update({'Durum': 'Fotoğraf hazır', 'Fotoğraf dosyası': '%s/%s' % (r['Marka'], t['Dosya']),
                  'Fotoğraf kaynağı': t['Fotograf kaynagi'], 'Raftaki adı': t['Raftaki adi (Turkiye)'],
                  'Bekleyenler listesinde': 'Hayır'})
    elif k in BT:
        b = BT[k]
        gr = GRUP[b['Grup'][0]]
        d.update({'Durum': gr[0], 'Alt neden': alt_tur(b['Grup']) if b['Grup'][0] == '4' else '',
                  'Neden (ayrıntı)': b['Neden'], 'Ne gerekiyor': b['Ne gerekiyor'], 'Bekleyenler listesinde': 'Evet'})
    else:
        d.update({'Durum': 'Takipte değil', 'Bekleyenler listesinde': 'Hayır',
                  'Neden (ayrıntı)': 'Ne fotoğrafı hazır ne de bekleyenler listesinde'})
    satir.append(d)
uyg = {d['Ürün kimliği'] for d in satir}
fazla = [r for r in K if not r['No']]                         # bizde var, uygulamada yok
bt_disi = [b for k, b in BT.items() if k not in uyg]         # bekleyenler tumu'nde olup uygulamada olmayan

# ---------- stil ----------
F = 'Arial'
LACI, GRI, BEYAZ = '1F3864', 'F2F2F2', 'FFFFFF'
RENK = {'Fotoğraf hazır': ('E2EFDA', '375623'), 'Onayınızı bekliyor': ('FFF2CC', '7F6000'),
        'Kopya kayıt': ('DDEBF7', '1F4E78'), 'Satışta değil': ('EDEDED', '404040'),
        'Uygun fotoğraf yok': ('FCE4D6', '833C0B'), 'Takipte değil': ('FFC7CE', '9C0006')}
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
oz['A4'] = ('KISACA:  Uygulamadaki %d ürünün %d tanesinin güncel fotoğrafı hazır. '
            'Sizden beklenenler: %d ürün için hangi ürün olduğu kararı ("Onayınızı bekliyor"), '
            '%d satıştan kalkmış ürün için "uygulamada kalsın mı" kararı. '
            '%d kopya kayıt uygulamada birleştirilebilir. %d ürünün kurala uyan fotoğrafını aramaya devam ediyoruz. '
            'Ayrıntılar "Bekleyenler" sayfasında gruplar halinde; grubun solundaki + işaretine tıklayınca ürünler açılır.') % (
    len(satir), _c['Fotoğraf hazır'], _c['Onayınızı bekliyor'], _c['Satışta değil'], _c['Kopya kayıt'], _c['Uygun fotoğraf yok'])
oz['A4'].font = Font(name=F, size=11, bold=True, color='1F3864')
oz['A4'].fill = PatternFill('solid', fgColor='DDEBF7')
oz['A4'].alignment = Alignment(wrap_text=True, vertical='center', indent=1)
oz['A4'].border = Border(left=Side(style='thick', color=LACI))
oz.row_dimensions[4].height = 78
oz['A6'] = 'Uygulamadaki toplam ürün'
oz['B6'] = '=COUNTA(%s!$A$5:$A$%d)' % (TU, NS)
oz['A6'].font = Font(name=F, size=11, bold=True)
oz['B6'].font = Font(name=F, size=14, bold=True, color=LACI)
oz['B6'].number_format = '#,##0'
oz['D6'] = 'Her ürün aşağıdaki durumlardan tam olarak birindedir.'
oz['D6'].font = Font(name=F, size=10, italic=True, color='595959')
r = blok(8, 'Durumlara göre dağılım', [
    ('Fotoğraf hazır', D('Fotoğraf hazır'), 'Güncel raf fotoğrafı bulundu, kontrol edildi, teslim klasöründe', RENK['Fotoğraf hazır'][0]),
    ('Onayınızı bekliyor', D('Onayınızı bekliyor'), GRUP['1'][1], RENK['Onayınızı bekliyor'][0]),
    ('Kopya kayıt', D('Kopya kayıt'), GRUP['2'][1], RENK['Kopya kayıt'][0]),
    ('Satışta değil', D('Satışta değil'), GRUP['3'][1], RENK['Satışta değil'][0]),
    ('Uygun fotoğraf yok', D('Uygun fotoğraf yok'), GRUP['4'][1], RENK['Uygun fotoğraf yok'][0]),
    ('Takipte değil', D('Takipte değil'), 'Hiçbir listede olmayan ürün (0 olmalı)', RENK['Takipte değil'][0]),
    ('Toplam (kontrol)', '=SUM(B10:B15)', 'Üstteki toplamla aynı olmalı', GRI)])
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
baslik(mz, 'Markalara Göre Durum', 'Her markada uygulamadaki ürün sayısı ve durumlara dağılımı. Hazır oranı %90 ve üstü yeşil, %50 altı kırmızı.', 8)
oz.cell(r + 1, 1, 'Markalara göre dağılım için "Marka Özeti" sayfasına bakınız.').font = Font(name=F, size=10, italic=True, color='595959')
oz, r = mz, 3
r += 1
r += 1
mbas = ('Marka', 'Toplam', 'Hazır', 'Hazır oranı', 'Onay', 'Kopya', 'Satışta değil', 'Uygun foto yok')
for j, h in enumerate(mbas, 1):
    c = oz.cell(r, j, h)
    c.font = Font(name=F, size=10, bold=True, color=BEYAZ)
    c.fill = PatternFill('solid', fgColor=LACI)
    c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    c.border = CER
oz.row_dimensions[r].height = 30
for c, w in zip('ABCDEFGH', (26, 11, 11, 13, 11, 11, 14, 16)):
    oz.column_dimensions[c].width = w
m0 = r + 1
for i, m in enumerate(sorted({d['Marka'] for d in satir}, key=str.lower), m0):
    oz.cell(i, 1, m)
    oz.cell(i, 2, '=COUNTIF(%s!$B$5:$B$%d,A%d)' % (TU, NS, i))
    for j, dur in ((3, 'Fotoğraf hazır'), (5, 'Onayınızı bekliyor'), (6, 'Kopya kayıt'), (7, 'Satışta değil'), (8, 'Uygun fotoğraf yok')):
        oz.cell(i, j, '=COUNTIFS(%s!$B$5:$B$%d,$A%d,%s!$E$5:$E$%d,"%s")' % (TU, NS, i, TU, NS, dur))
    oz.cell(i, 4, '=IFERROR(C%d/B%d,0)' % (i, i)).number_format = '0%'
    for j in range(1, 9):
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
for j, L in ((2, 'B'), (3, 'C'), (5, 'E'), (6, 'F'), (7, 'G'), (8, 'H')):
    oz.cell(m1 + 1, j, '=SUM(%s%d:%s%d)' % (L, m0, L, m1))
oz.cell(m1 + 1, 4, '=IFERROR(C%d/B%d,0)' % (m1 + 1, m1 + 1)).number_format = '0%'
for j in range(1, 9):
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
       'Fotoğraf dosyası', 'Fotoğraf kaynağı', 'Raftaki adı', 'Bekleyenler listesinde', 'Ürün kimliği']
baslik(ws, 'Tüm Ürünler — %d ürün' % len(satir),
       'Uygulamadaki her ürün tek satır. Durum sütunu renklidir; başlıklardaki oklarla süzebilir, sıralayabilirsiniz.', len(bas))
satir.sort(key=lambda d: (d['Marka'].lower(), d['Ürün adı'].lower()))
tablo(ws, bas, satir, 4, 'TumUrunler',
      {'No': 7, 'Marka': 16, 'Ürün adı': 46, 'Kategori': 13, 'Durum': 19, 'Alt neden': 17, 'Neden (ayrıntı)': 60,
       'Ne gerekiyor': 30, 'Fotoğraf dosyası': 44, 'Fotoğraf kaynağı': 22, 'Raftaki adı': 44, 'Bekleyenler listesinde': 13,
       'Ürün kimliği': 26}, sar=('Ürün adı', 'Neden (ayrıntı)', 'Ne gerekiyor', 'Raftaki adı'), durum_sut='Durum')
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
b2 = ['No', 'Marka', 'Ürün adı', 'Raftaki adı', 'Fotoğraf dosyası', 'Fotoğraf kaynağı', 'Ürün kimliği']
baslik(ws, 'Fotoğrafı Hazır Ürünler — %d ürün' % len(es),
       'Markalara göre gruplu. Bir markanın ürünlerini görmek için solundaki + işaretine tıklayın '
       '(hepsini açmak için sol üstteki 2 düğmesi). Fotoğraf dosyası Şeyma zip\'indeki yol ile aynıdır.', len(b2))
mg = collections.defaultdict(list)
for d in es:
    mg[d['Marka']].append(d)
gruplu(ws, b2, [(m, '', RENK['Fotoğraf hazır'][0], mg[m], None) for m in sorted(mg, key=str.lower)],
       {'No': 7, 'Marka': 16, 'Ürün adı': 46, 'Raftaki adı': 50, 'Fotoğraf dosyası': 50, 'Fotoğraf kaynağı': 24,
        'Ürün kimliği': 26}, sar=('Ürün adı', 'Raftaki adı', 'Fotoğraf dosyası'))

bk = [d for d in satir if d['Durum'] != 'Fotoğraf hazır']
ws = wb.create_sheet('Bekleyenler')
ws.sheet_view.showGridLines = False
b3 = ['No', 'Marka', 'Ürün adı', 'Durum', 'Alt neden', 'Neden (ayrıntı)', 'Ne gerekiyor', 'Ürün kimliği']
baslik(ws, 'Fotoğrafı Hazır Olmayanlar — %d ürün' % len(bk),
       'Nedenlerine göre gruplu. Grubun solundaki + işaretine tıklayınca ürünler açılır '
       '(hepsini açmak için sol üstteki 3 düğmesi). _BEKLEYENLER_TUMU.csv ile birebir aynıdır.', len(b3))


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
    ('2) SATIŞTA DEĞİL', 'Ne yapmalısınız: bu ürünler uygulamada kalsın mı, kaldırılsın mı karar verin.',
     RENK['Satışta değil'][0], dur('Satışta değil'), by(dur('Satışta değil'), 'Marka')),
    ('3) KOPYA KAYIT', 'Ne yapmalısınız: uygulamada asıl kayıtla birleştirin; fotoğraf asıl kayıtta hazır.',
     RENK['Kopya kayıt'][0], dur('Kopya kayıt'), by(dur('Kopya kayıt'), 'Marka')),
    ('4) UYGUN FOTOĞRAF YOK', 'Sizden bir şey beklenmiyor: kurala uyan fotoğrafı aramaya devam ediyoruz.',
     RENK['Uygun fotoğraf yok'][0], dur('Uygun fotoğraf yok'), by(dur('Uygun fotoğraf yok'), 'Alt neden')),
]
if dur('Takipte değil'):
    gruplar.append(('5) TAKİPTE DEĞİL', '', RENK['Takipte değil'][0], dur('Takipte değil'), None))
gruplu(ws, b3, gruplar, {'No': 7, 'Marka': 16, 'Ürün adı': 44, 'Durum': 19, 'Alt neden': 18,
                         'Neden (ayrıntı)': 70, 'Ne gerekiyor': 32, 'Ürün kimliği': 26},
       sar=('Ürün adı', 'Neden (ayrıntı)', 'Ne gerekiyor'))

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
ac += [(GRUP[g][0], GRUP[g][1]) for g in '1234']
ac += [('Takipte değil', 'Hiçbir listede olmayan ürün. Bu raporda 0 olmalıdır.'),
       ('Fotoğraf kuralı', 'Yalnız ürünün kendisi; kutu, süs, rozet, mağaza etiketi yok; ürün kesilmemiş; yazılar okunur; saf beyaz zemin; '
        'ürün düz duruyor, eğik çekim ve sert gölge yok. Kurala uymayan fotoğraf teslim edilmez, "Uygun fotoğraf yok" olarak bekler.'),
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
                                   'Bekleyenler': 'C55A11', 'Uygulamada Olmayanlar': '7F7F7F', 'Açıklamalar': 'BF9000'}[s.title]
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
