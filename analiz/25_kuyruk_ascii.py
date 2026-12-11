# -*- coding: utf-8 -*-
"""Fotografi olmayan urunler icin ASCII arama kuyrugu.

Kaynak: analiz/veri.json (panelin kendisi) - durumu "yok" olan her urun.
Boylece kuyruk her zaman panelle ayni gercegi gosterir; onceki denemede
adres bulunup da indirilemeyen urunler kendiliginden tekrar kuyruga girer.

Aksanlar katlanir (Turkce harfler once elle, kalani unicodedata ile),
tekrar eden marka onekleri sadelestirilir.

    python analiz/25_kuyruk_ascii.py
    -> analiz/kuyruk_ascii.json   [[urun_id_ilk8, sorgu], ...]
"""
import json, re, unicodedata

TR = {u'ı': 'i', u'İ': 'I', u'ş': 's', u'Ş': 'S', u'ğ': 'g', u'Ğ': 'G'}


def fold(s):
    s = ''.join(TR.get(c, c) for c in s)
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return s.encode('ascii', 'ignore').decode('ascii')


def sadelestir(q):
    for eski in ("L Oral Paris L Oreal", "L Oreal Paris L Oreal",
                 "L Oreal Paris L Oral", "L Oral Paris L Oral"):
        q = q.replace(eski, "L'Oreal Paris")
    q = re.sub(r"\bL Or[ae]l\b", "L'Oreal", q)
    q = re.sub(r"\bL or[ae]l\b", "L'Oreal", q)
    while "L'Oreal Paris L'Oreal" in q:
        q = q.replace("L'Oreal Paris L'Oreal", "L'Oreal")
    q = q.replace("L'Oreal L'Oreal", "L'Oreal")
    q = re.sub(r"\bI m From\b", "I'm From", q)
    q = re.sub(r"\bCrme\b", "Creme", q)
    q = re.sub(r"\bSrum\b", "Serum", q)
    return ' '.join(q.split())


def marka_tekrari(marka, ad):
    """Ad zaten marka ile basliyorsa markayi bir kez yaz."""
    m, a = fold(marka).lower(), fold(ad).lower()
    kok = m.split()[0] if m else ''
    if kok and a.startswith(kok):
        return ad
    return marka + ' ' + ad


def main():
    v = json.load(open('analiz/veri.json', encoding='utf-8'))
    out = []
    for u in v['urunler']:
        if u['d'] != 'yok':
            continue
        ham = marka_tekrari(u['m'], u['n'])
        q = fold(ham).replace('"', ' ').replace(chr(92), ' ')
        out.append([u['i'][:8], sadelestir(q)])
    json.dump(out, open('analiz/kuyruk_ascii.json', 'w', encoding='utf-8'),
              ensure_ascii=True, separators=(',', ':'))
    print('fotografsiz urun: %d  -> analiz/kuyruk_ascii.json' % len(out))


if __name__ == '__main__':
    main()
