# -*- coding: utf-8 -*-
"""Kopya kayitlari birlestirir: her gruptan bir tane kalir, otekiler silinir.

Kalan kayit rastgele secilmez. Sirayla bakilir:
  1 fotografi calisan varsa o kalir
  2 yoksa fotograf adayi olan kalir
  3 yoksa detay metni olan kalir
  4 esitse adi en eksiksiz olan kalir (marka oneki, boyut, uzunluk)

Silinen kayitta fotograf ya da detay varsa, KALAN kayda tasinir. Yani hicbir
fotograf kaybolmaz - senin dedigin gibi, bir tanesi kalir, fotografi da kalir.

Cikti
  analiz/kopya_birlestirme.csv  ne tutulacak, ne silinecek, fotograf nereden gelecek
  analiz/silinecekler.csv       yalnizca silinecek kimlikler (Firestore icin)
  analiz/birlesme_haritasi.json silinen_id -> kalan_id
  analiz/katalog_temiz.json     kopyalari ayiklanmis katalog
"""
import sys, json, io, csv
sys.path.insert(0, 'analiz')
from ortak import load_catalog, load_csv, fold

SIRALAMA = {'calisiyor': 3, 'aday': 2, 'yok': 0}


def ad_puani(p):
    """Adi ne kadar eksiksiz? Marka oneki ve uzunluk lehte."""
    n = p['name']
    puan = len(n) / 100.0
    if fold(n).startswith(fold(p['brand']).split()[0][:5]):
        puan += 1.0
    if '(' in n and ')' in n:          # "(Discontinued)" gibi notlar aleyhte
        puan -= 0.5
    return puan


def main():
    cat = load_catalog()
    by_id = {p['id']: p for p in cat}
    rows = {r['urun_id']: r for r in load_csv()}
    yeni = {x['id']: x for x in json.load(open('analiz/yeni_fotograflar.json', encoding='utf-8'))}
    try:
        det = json.load(open('analiz/detaylar.json', encoding='utf-8'))
    except Exception:
        det = {}
    gruplar = json.load(open('analiz/kopyalar.json', encoding='utf-8'))

    def durum(pid):
        if (rows.get(pid, {}).get('yeni_fotograf_adresi') or '').strip():
            return 'calisiyor'
        return 'aday' if pid in yeni else 'yok'

    def foto(pid):
        a = (rows.get(pid, {}).get('yeni_fotograf_adresi') or '').strip()
        if a:
            return a, 'uygulamada'
        if pid in yeni:
            return yeni[pid]['foto'], yeni[pid]['kaynak']
        return '', ''

    satirlar, harita, silinecek = [], {}, []
    tasinan_foto = tasinan_detay = 0

    for i, g in enumerate(gruplar, 1):
        uyeler = [by_id[u['id']] for u in g['urunler'] if u['id'] in by_id]
        if len(uyeler) < 2:
            continue
        uyeler.sort(key=lambda p: (-SIRALAMA[durum(p['id'])],
                                   -(1 if p['id'] in det else 0),
                                   -ad_puani(p), p['id']))
        kalan, silinenler = uyeler[0], uyeler[1:]

        k_foto, k_kaynak = foto(kalan['id'])
        nereden = ''
        if not k_foto:
            for s in silinenler:
                f, kk = foto(s['id'])
                if f:
                    k_foto, k_kaynak, nereden = f, kk, s['id']
                    tasinan_foto += 1
                    break
        if kalan['id'] not in det:
            for s in silinenler:
                if s['id'] in det:
                    det[kalan['id']] = det[s['id']]
                    tasinan_detay += 1
                    break

        satirlar.append([i, g['kademe'], kalan['brand'], kalan['name'], kalan['id'],
                         'TUT', k_kaynak or 'fotograf yok',
                         ('fotograf ' + nereden + ' kaydindan tasindi') if nereden else ''])
        for s in silinenler:
            satirlar.append([i, g['kademe'], s['brand'], s['name'], s['id'],
                             'SIL', '', 'birlestirildi -> ' + kalan['id']])
            harita[s['id']] = kalan['id']
            silinecek.append((s['id'], s['brand'], s['name'], kalan['id'], kalan['name']))

    # Elle verilen kopya kararlari (analiz/elle_kopyalar.csv). Otomatik tespit
    # bunlari yakalamiyor (adlar farkli yazilmis); her satir gozle dogrulandi.
    # Kalan kayit burada siralamayla degil, satirda yazdigi gibi secilir.
    try:
        elle = load_csv('analiz/elle_kopyalar.csv')
    except Exception:
        elle = []
    for r in elle:
        sid, kid = r['silinecek_id'].strip(), r['kalan_id'].strip()
        if sid not in by_id or kid not in by_id or sid in harita or kid in harita:
            continue
        s, kalan = by_id[sid], by_id[kid]
        if kid not in det and sid in det:
            det[kid] = det[sid]
            tasinan_detay += 1
        satirlar.append(['elle', 'E', kalan['brand'], kalan['name'], kid, 'TUT', '', r.get('neden', '')])
        satirlar.append(['elle', 'E', s['brand'], s['name'], sid, 'SIL', '', 'birlestirildi -> ' + kid])
        harita[sid] = kid
        silinecek.append((sid, s['brand'], s['name'], kid, kalan['name']))

    # --- ciktilar ---
    with io.open('analiz/kopya_birlestirme.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['grup', 'kademe', 'marka', 'urun_adi', 'urun_id', 'islem',
                    'fotograf_kaynagi', 'not'])
        w.writerows(satirlar)

    with io.open('analiz/silinecekler.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['silinecek_id', 'marka', 'silinecek_ad', 'kalan_id', 'kalan_ad'])
        w.writerows(silinecek)

    json.dump(harita, open('analiz/birlesme_haritasi.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    json.dump(det, open('analiz/detaylar.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)

    temiz = [p for p in cat if p['id'] not in harita]
    json.dump(temiz, open('analiz/katalog_temiz.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)

    print('kopya grubu           : %d' % len(gruplar))
    print('silinecek kayit       : %d' % len(harita))
    print('katalog  %d -> %d' % (len(cat), len(temiz)))
    print()
    print('fotografi silinenden kalana tasinan : %d urun' % tasinan_foto)
    print('detayi  silinenden kalana tasinan   : %d urun' % tasinan_detay)
    print('fotografsiz kalan grup              : %d' %
          sum(1 for s in satirlar if s[5] == 'TUT' and s[6] == 'fotograf yok'))
    print()
    print('-> analiz/silinecekler.csv        (Firestore icin kimlik listesi)')
    print('-> analiz/kopya_birlestirme.csv   (tut/sil kararlari, denetim icin)')
    print('-> analiz/birlesme_haritasi.json  (silinen -> kalan)')
    print('-> analiz/katalog_temiz.json      (%d urun)' % len(temiz))


if __name__ == '__main__':
    main()
