# -*- coding: utf-8 -*-
"""Fotograf dosya adlarini urun adindan uretir.

Firebase kimlikleri (LfHefkJChjasLqkH1QrM) insan icin okunmaz. Dosya adi
urunun kendi adindan turetilirse hem klasorde arama yapilabilir hem de bir
dosyanin hangi urune ait oldugu ilk bakista anlasilir.

    "Avene Cold Cream Lip Balm"  ->  avene-cold-cream-lip-balm.webp

Ayni ada sahip iki urun varsa ikincisine -2, ucuncuye -3 eklenir. Numaralama
urun kimligine gore siralanarak yapilir; yani her calistirmada ayni sonuc
cikar, dosya adlari kaymaz.
"""
import re
import unicodedata

TR = {u'ı': 'i', u'İ': 'i', u'ş': 's', u'Ş': 's', u'ğ': 'g', u'Ğ': 'g',
      u'ü': 'u', u'Ü': 'u', u'ö': 'o', u'Ö': 'o', u'ç': 'c', u'Ç': 'c'}

EN_UZUN = 90


def slug(s):
    s = ''.join(TR.get(c, c) for c in (s or ''))
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = s.lower().replace('&', ' ve ').replace('%', ' yuzde ').replace('+', ' arti ')
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    s = re.sub(r'-{2,}', '-', s)
    if len(s) > EN_UZUN:
        s = s[:EN_UZUN].rsplit('-', 1)[0]
    return s or 'urun'


def urun_slug(marka, ad):
    """Ad zaten marka ile basliyorsa markayi tekrar yazma."""
    m, a = slug(marka), slug(ad)
    if not m:
        return a
    if a.startswith(m + '-') or a == m:
        return a
    kok = m.split('-')[0]
    if kok and (a.startswith(kok + '-') or a == kok):
        return a
    return (m + '-' + a)[:EN_UZUN].rstrip('-')


def harita(urunler, uzanti='.webp'):
    """[{id, brand/marka, name/ad}] -> {urun_id: 'dosya-adi.webp'}

    Cakisma olursa -2, -3 ... eklenir; sira urun kimligine gore sabittir."""
    out, sayac = {}, {}
    for p in sorted(urunler, key=lambda x: x.get('id', '')):
        marka = p.get('brand', p.get('marka', ''))
        ad = p.get('name', p.get('ad', ''))
        temel = urun_slug(marka, ad)
        n = sayac.get(temel, 0) + 1
        sayac[temel] = n
        out[p['id']] = (temel if n == 1 else '%s-%d' % (temel, n)) + uzanti
    return out
