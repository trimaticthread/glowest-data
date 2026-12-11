# -*- coding: utf-8 -*-
"""Şeyma'nin kapsam kurali (25.10.2026): makyaj temizleme suyu / misel su, kagit (sheet) maske ve akne urunleri sisteme alinmaz.

    python analiz/72_kapsam.py            uygulamadaki urunleri tarar -> analiz/guncel/_kapsam_disi.csv
    from importlib ... kapsam(ad, raf)    yeni marka cekimlerinde ayni kural (73_marka_katalog.py kullanir)
Donus: (tur, seviye, eslesen)  seviye 'kesin' = sistemden cikar, 'sinirda' = Şeyma karar versin, ya da None.
Kurallar adda VE raftaki (Turkiye) adda aranir; buyuk/kucuk harf ve Turkce harf farki yok sayilir.
"""
import re, io, csv, glob, os, unicodedata


def sade(s):
    s = (s or '').replace('İ', 'i').replace('I', 'ı').lower().replace('ı', 'i')
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'\s+', ' ', s)


KURAL = [
    # (tur, seviye, desen)  -- desenler sade() edilmis metinde aranir (Turkce harfsiz)
    ('Makyaj temizleme suyu / misel su', 'kesin',
     r'micellar water|micellar su|misel su|micellar cleansing water|micellar makyaj temizleme suyu|eau micellaire|\bh2o\b|'
     r'makeup remover|make-up remover|make up remover|makyaj temizleme suyu|makyaj temizleyici su|temizleme suyu|cleansing water|'
     r'eye make-?up|goz makyaj|demaquillant|(bi-?phase|cift fazli|iki fazli).*(makyaj|make-?up|goz|eye)|lid & lash|lid and lash'),
    ('Makyaj temizleme suyu / misel su', 'sinirda', r'micellar|misel|micelle'),
    ('Kağıt (sheet) maske', 'kesin',
     r'sheet mask|sheet maske|kagit maske|kagit yuz maskesi|tissue mask|tissue mark|bez maske|gauze mask|hydrogel|hidrojel|'
     r'mask sheet|mask pack|cotton mask|selulozik maske|tek kullanimlik maske|eye patch|goz bandi|goz pedi|goz alti pedi|'
     r'serum mask|ampoule mask|essence mask|maske 1 adet|1 adet maske'),
    ('Akne ürünü', 'sinirda', r'akne sonrasi|post-?acne|sivilce izi|akne izi'),
    ('Akne ürünü', 'kesin',
     r'\bacne\b|\bakne\b|akne karsit|anti-?acne|antiacne|sivilce|pimple|anti-?blemish solution|anti-?imperfection|kusur karsit|cilt kusur|'
     r'\bac collection|\bac fighting|\bac cure|spot treatment|siyah nokta karsit'),
    ('Akne ürünü', 'sinirda',
     r'blemish|akneye egilim|acne-?prone|akne egilimli|effaclar|cleanance|sebium|normaderm|pure active|salicylic|salisilik|\bbha\b|'
     r'blackhead|siyah nokta|purifying|arindirici jel|yagli ve karma'),
]
KURAL = [(t, s, re.compile(d)) for t, s, d in KURAL]
# "akneye egilimli" gibi ifadeler kesin desenlerden "akne" ile yakalanmasin
KORU = re.compile(r'akneye egilim|akne egilimli|acne-?prone')
# makyaj temizleme yagi / balmi / sutu temizleyicidir, misel su degil
YAG = re.compile(r'cleansing (oil|balm|milk)|temizleme (yagi|balmi|sutu)|cleansing gel|temizleme jeli')


def kapsam(ad, raf=''):
    m = sade(ad) + ' | ' + sade(raf)
    temiz = KORU.sub(' ', m)
    for tur, sev, d in KURAL:
        x = d.search(temiz if sev == 'kesin' else m)
        if not x:
            continue
        if tur.startswith('Makyaj') and YAG.search(m) and not re.search(r'micellar|misel|micelle|h2o|su\b|water', m):
            continue
        return tur, sev, x.group(0)
    return None


if __name__ == '__main__':
    U = list(csv.DictReader(io.open('urunler.csv', encoding='utf-8-sig')))
    RAF = {}
    for f in glob.glob('guncel-fotograflar/*/_liste.csv'):
        for r in csv.DictReader(io.open(f, encoding='utf-8-sig')):
            RAF[r['Urun kimligi']] = r['Raftaki adi (Turkiye)']
    out = []
    for u in U:
        k = kapsam(u['urun_adi'], RAF.get(u['urun_id'], ''))
        if k:
            out.append([u['marka'], u['urun_id'], u['urun_adi'], RAF.get(u['urun_id'], ''), k[0], k[1], k[2]])
    with io.open('analiz/guncel/_kapsam_disi.csv', 'w', encoding='utf-8-sig', newline='') as fo:
        w = csv.writer(fo)
        w.writerow(['marka', 'urun_id', 'ad', 'raftaki_ad', 'tur', 'seviye', 'eslesen'])
        w.writerows(out)
    import collections
    print(len(out), collections.Counter((o[4], o[5]) for o in out))
