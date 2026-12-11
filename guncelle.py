# -*- coding: utf-8 -*-
"""CHECKPOINT - her degisiklikten sonra bunu calistir.

Butun zinciri sirayla isletir ve paneli yeniden kurar. Panel her zaman en son
durumu gosterir; ara adimlarin ciktilarina bakmaya gerek yok.

    python guncelle.py            tam zincir
    python guncelle.py --hizli    indirme ve dogrulamayi atla (yalniz yeniden kur)

Zincir
   1 kopya tespiti          kopyalar.csv
   2 gozle red listesi      red_listesi.json      (13_red.py)
   3 eslestirme             yeni_fotograflar.csv  (2_foto.py)
   4 adres dogrulama        olu_adresler.json     (8_dogrula.py)
   5 eslestirme (temiz)     olu adresler cikarilmis
   6 fotograf indirme       fotograflar/          (11_foto_indir.py)
   7 kopya birlestirme      silinecekler.csv      (14_kopya_birlestir.py)
   8 detay cikarma          detaylar.json         (5_detay.py)
   9 INCI tamamlama         detaylar.json         (29_inci_detay.py)
  10 icerik uyarilari       detaylar.json         (6_uyari.py)
  10 panel verisi           veri.json             (4_html.py)
  11 panel kurulumu         foto-paneli.html
"""
import subprocess, sys, os, time, json

HIZLI = '--hizli' in sys.argv
PY = sys.executable

ADIMLAR = [
    ('kopya tespiti',        ['analiz/1_duplicate.py'],        False),
    ('gozle red listesi',    ['analiz/13_red.py'],             False),
    ('gozle red (2. tur)',   ['analiz/13_red.py', '--vazgec'], False),
    ('elle eslesmeler',      ['analiz/32_elle_eslesme.py', '--yaz'], False),
    ('gorsel adaylari',      ['analiz/23_gorsel_ekle.py'],     True),
    ('eslestirme',           ['analiz/2_foto.py'],             False),
    ('ek adaylari kat',      ['analiz/22_birlestir.py'],       False),
    ('adres dogrulama',      ['analiz/8_dogrula.py'],          True),
    ('eslestirme (temiz)',   ['analiz/2_foto.py'],             True),
    ('ek adaylari kat (2)',  ['analiz/22_birlestir.py'],       False),
    ('fotograf indirme',     ['analiz/11_foto_indir.py'],      True),
    ('kopya birlestirme',    ['analiz/14_kopya_birlestir.py'], False),
    ('detay cikarma',        ['analiz/5_detay.py'],            False),
    ('INCI (incidecoder)',   ['analiz/29_inci_detay.py'],      False),
    ('sayfa detaylari',      ['analiz/34_sayfa_detay.py', '--hepsi'], True),
    ('icerik uyarilari',     ['analiz/6_uyari.py'],            False),
    ('panel verisi',         ['analiz/4_html.py'],             False),
    ('panel kurulumu',       ['analiz/_kur.py'],               False),
    ('arama kuyrugu',        ['analiz/25_kuyruk_ascii.py'],     False),
]


def calistir(ad, komut):
    t = time.time()
    orta = os.environ.copy()
    orta['PYTHONIOENCODING'] = 'utf-8'
    s = subprocess.run([PY] + komut, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', env=orta)
    sure = time.time() - t
    if s.returncode != 0:
        print('  HATA (%s):' % ad)
        print((s.stderr or s.stdout or '')[-900:])
        return None
    print('  %-22s %5.1f sn' % (ad, sure))
    return s.stdout or ''


def sayi(metin, anahtar):
    for l in (metin or '').splitlines():
        if anahtar in l:
            for p in l.replace(':', ' ').split():
                if p.isdigit():
                    return int(p)
    return None


def main():
    kok = os.path.dirname(os.path.abspath(__file__))
    os.chdir(kok)
    print('GlowGuide guncelleme - %s\n' % time.strftime('%d.%m.%Y %H:%M'))

    ozet = {}
    for ad, komut, agir in ADIMLAR:
        if HIZLI and agir:
            print('  %-22s atlandi (--hizli)' % ad)
            continue
        cikti = calistir(ad, komut)
        if cikti is None:
            print('\nZincir durdu: %s' % ad)
            return 1
        if ad == 'eslestirme (temiz)' or ad == 'eslestirme':
            ozet['aday'] = sayi(cikti, 'YENI ADAY FOTOGRAF')
        if ad == 'kopya birlestirme':
            ozet['silinen_kopya'] = sayi(cikti, 'silinecek kayit')
        if ad == 'detay cikarma':
            ozet['detay'] = sayi(cikti, 'detay baglanan')

    try:
        v = json.load(open('analiz/veri.json', encoding='utf-8'))
        s = v['sayim']
        print('\nPANEL GUNCEL')
        print('  essiz urun        : %d  (%d kopya birlestirildi)'
              % (len(v['urunler']), v.get('silinen_kopya', 0)))
        print('  fotografi VAR     : %d' % s.get('var', 0))
        print('  fotografi YOK     : %d' % s.get('yok', 0))
        print('  kapsam            : %%%.0f' % (100 * s.get('var', 0) / len(v['urunler'])))
        print('  detay metni olan  : %d' % v.get('detay_sayisi', 0))
        print('  gomulu fotograf   : %d' % v.get('foto_gomulu', 0))
        print('  capraz teyit      : %d' % v.get('capraz_dogrulanan', 0))
    except Exception as e:
        print('panel ozeti okunamadi:', e)

    print('\n-> foto-paneli.html  (%.1f MB)'
          % (os.path.getsize('foto-paneli.html') / 1048576))
    print('   Yayinlamak icin panel dosyasini yeniden yayinla.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
