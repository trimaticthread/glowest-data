# -*- coding: utf-8 -*-
"""Tum markalarin _bekleyenler.csv dosyalarini tek listede toplar ve kategorize eder.
    python analiz/60_bekleyen_ana.py
Cikti: analiz/guncel/_bekleyen_ana.csv (marka, id, ad, kategori, neden, gereken, eski_ad, yeni_ad)
       guncel-fotograflar/_BEKLEYENLER_TUMU.csv (gruplu, kullaniciya giden)
analiz/guncel/ai_mod/kararlar.json varsa (Google AI Modu + magaza dogrulamasi), oradaki kategori ve neden metinden cikarilani ezer.
"""
import glob, csv, io, os, re, json, collections

GRUP = {
    'karar': '1 - Sizin kararınız gerekiyor (hangi ürün / ton / varyant)',
    'kopya': '2 - Kopya kayıt: uygulamada asıl kayıtla birleştirilebilir',
    'adi_degisti': '3 - Adı değişti: yeni adıyla fotoğraf aranıyor',
    'uretimden_kalkti': '4 - Üretimden kalktı / satışı durduruldu',
    'yurt_disi': "5 - Türkiye'de satılmıyor (yalnız yurt dışında)",
    'satistan_kalkmis': '6 - Satışta değil (henüz doğrulanmadı)',
    'kutulu': '7 - Fotoğraf var ama kutuyla iç içe',
    'suslu': '7 - Fotoğraf var ama süslü/lekeli/rozetli',
    'kucuk': '7 - Fotoğraf var ama küçük, yazılar okunmuyor',
    'diger': '7 - Diğer kalite sorunu',
    'zemin': '7 - Fotoğraf var ama zemin/kenar sorunu',
    'erisim': '7 - Site erişimi engelli',
}


def kategori(t):
    t = t.lower()
    if 'aynı ürün' in t or 'kopya' in t:
        return 'kopya'
    if ('pazar' in t and 'ürünü' in t) or "yalnız abd'de" in t:
        return 'yurt_disi'
    if 'resmi sitesinde de yok' in t or 'sitesinde de artık yok' in t:
        return 'uretimden_kalkti'
    if 'kalkmış' in t or 'üretimden' in t or 'artık yok' in t or ('satılmıyor' in t and ('de yok' in t or 'bulunamadı' in t)):
        return 'satistan_kalkmis'
    if 'engelli' in t or 'erişimi' in t or 'elle kaydedil' in t:
        return 'erisim'
    if 'küçük' in t or 'okunmuyor' in t or 'net değil' in t:
        return 'kucuk'
    if 'kutu' in t:
        return 'kutulu'
    if 'leke' in t or 'süs' in t or 'rozet' in t or 'doku' in t:
        return 'suslu'
    if 'zemin' in t or 'kenar' in t or 'kesik' in t:
        return 'zemin'
    if 'teyit' in t or 'doğrulan' in t or 'seçilecek' in t or 'belirsiz' in t:
        return 'karar'
    return 'diger'


KARAR = {}
if os.path.exists('analiz/guncel/ai_mod/kararlar.json'):
    KARAR = json.load(open('analiz/guncel/ai_mod/kararlar.json', encoding='utf-8'))

TES = set()
for f in glob.glob('guncel-fotograflar/*/_liste.csv'):
    TES |= {r['Urun kimligi'] for r in csv.DictReader(io.open(f, encoding='utf-8-sig'))}


def guncel_neden(n):
    """'... (asil id), fotografi teslim edildi' yazip asil kaydi sonradan bekleyene alinanlari duzeltir."""
    m = re.search(r'\(([A-Za-z0-9]{20})\), fotoğrafı teslim edildi', n)
    if m and m.group(1) not in TES:
        n = n.replace(', fotoğrafı teslim edildi', '; asıl kaydın da kurala uyan fotoğrafı henüz yok')
    return n


rows = []
for f in sorted(glob.glob('guncel-fotograflar/*/_bekleyenler.csv')):
    m = os.path.basename(os.path.dirname(f))
    for r in csv.reader(io.open(f, encoding='utf-8-sig')):
        if not r or r[0] == 'Uygulamadaki ad' or len(r) < 4:
            continue
        k, neden, gereken, eski, yeni = kategori(' '.join(r)), guncel_neden(r[2]), r[3], '', ''
        if r[1] in KARAR:
            x = KARAR[r[1]]
            k, neden, gereken = x['kategori'], x['neden'], x['gereken']
            eski, yeni = x.get('eski_ad', ''), x.get('yeni_ad', '')
        rows.append([m, r[1], r[0], k, neden, gereken, eski, yeni])
with io.open('analiz/guncel/_bekleyen_ana.csv', 'w', encoding='utf-8-sig', newline='') as fo:
    w = csv.writer(fo)
    w.writerow(['marka', 'urun_id', 'ad', 'kategori', 'neden', 'gereken', 'eski_ad', 'yeni_ad'])
    w.writerows(rows)
with io.open('guncel-fotograflar/_BEKLEYENLER_TUMU.csv', 'w', encoding='utf-8-sig', newline='') as fo:
    w = csv.writer(fo)
    w.writerow(['Grup', 'Marka', 'Uygulamadaki ad', 'Ürün kimliği', 'Neden', 'Ne gerekiyor', 'Eski ad', 'Yeni ad'])
    for r in sorted(rows, key=lambda r: (GRUP[r[3]], r[0], r[2])):
        w.writerow([GRUP[r[3]], r[0], r[2], r[1], r[4], r[5], r[6], r[7]])
c = collections.Counter(r[3] for r in rows)
print(len(rows), dict(c))
