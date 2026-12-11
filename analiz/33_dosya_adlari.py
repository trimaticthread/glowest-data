# -*- coding: utf-8 -*-
"""fotograflar/ klasorundeki dosyalari urun adiyla yeniden adlandirir.

Once dosyalar Firebase kimligiyle duruyordu (LfHefkJChjasLqkH1QrM.webp).
Bu betik onlari urun adindan turetilmis adlara cevirir:

    avene-cold-cream-lip-balm.webp
    clinique-moisture-surge-100h-auto-replenishing-hydrator.webp

Kimlik <-> dosya adi esleme analiz/foto_adlari.json dosyasina yazilir;
uygulama ve panel bu dosyadan cozer.

    python analiz/33_dosya_adlari.py          ne yapacagini yazar, dokunmaz
    python analiz/33_dosya_adlari.py --uygula dosyalari gercekten adlandirir
"""
import sys, os, json
sys.path.insert(0, 'analiz')
from adlandirma import harita

KLASOR = 'fotograflar'
HARITA = 'analiz/foto_adlari.json'


def main():
    uygula = '--uygula' in sys.argv
    cat = json.load(open('analiz/katalog_temiz.json', encoding='utf-8'))
    h = harita(cat)
    json.dump(h, open(HARITA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('esleme yazildi: %s  (%d urun)' % (HARITA, len(h)))

    varolan = set(os.listdir(KLASOR)) if os.path.isdir(KLASOR) else set()
    tersi = {v: k for k, v in h.items()}

    tasinacak, zaten, sahipsiz = [], 0, []
    for f in sorted(varolan):
        kok = f[:-5] if f.endswith('.webp') else f
        if f in tersi:                      # zaten dogru adda
            zaten += 1
            continue
        hedef = h.get(kok)
        if hedef:
            tasinacak.append((f, hedef))
        else:
            sahipsiz.append(f)

    print('yeniden adlandirilacak : %d' % len(tasinacak))
    print('zaten dogru adda       : %d' % zaten)
    print('katalogda karsiligi yok: %d' % len(sahipsiz))
    for a, b in tasinacak[:5]:
        print('   %s  ->  %s' % (a, b))

    if not uygula:
        print('\n(gercekten yapmak icin: python analiz/33_dosya_adlari.py --uygula)')
        return 0

    n, hata = 0, 0
    for a, b in tasinacak:
        try:
            os.replace(os.path.join(KLASOR, a), os.path.join(KLASOR, b))
            n += 1
        except Exception as e:
            hata += 1
            print('   HATA %s: %s' % (a, e))
    print('\nadlandirilan: %d   hata: %d' % (n, hata))
    return 0


if __name__ == '__main__':
    sys.exit(main())
