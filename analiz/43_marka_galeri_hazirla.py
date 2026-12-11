# -*- coding: utf-8 -*-
"""Bir markanin kayitlari icin resmi site + Dermoeczanem adaylarini indirir,
37_galeri.py icin galeri CSV'si yazar.

    python analiz/43_marka_galeri_hazirla.py <Marka> <resmi.csv> <esleme.json> <dermo.csv> <cikti_kok>

esleme.json: {urun_id: resmi_sayfa_adresi}   (bos = resmi sayfa yok)
Dermoeczanem adayi: basliktaki kelimelerle kayit adinin en cok ortusen 2 satiri
(-K kucuk gorsel yerine -B 800px surumu).
"""
import sys, os, io, csv, re, json, unicodedata, urllib.request, concurrent.futures as cf

UA = {'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/130.0 Safari/537.36')}


def sade(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9+]+', ' ', s).split()


def indir(t):
    u, yol = t
    if os.path.exists(yol) and os.path.getsize(yol):
        return 1
    for _ in range(3):
        try:
            veri = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read(); open(yol, 'wb').write(veri)
            return 1
        except Exception:
            pass
    return 0


def main():
    marka, resmi_csv, esleme, dermo_csv, kok = sys.argv[1:6]
    kayit = [r for r in csv.DictReader(io.open("urunler.csv", encoding="utf-8-sig")) if r["marka"] == marka]
    es0 = json.load(open(esleme, encoding="utf-8"))
    if os.environ.get("YALNIZ_ESLEME"):
        kayit = [r for r in kayit if r["urun_id"] in es0]
    resmi = {r['adres']: r['fotolar'].split() for r in csv.DictReader(io.open(resmi_csv, encoding='utf-8-sig'))}
    es = json.load(open(esleme, encoding='utf-8'))
    dermo = list(csv.DictReader(io.open(dermo_csv, encoding='utf-8-sig')))
    marka_k = set(sade(marka))
    isler, satirlar, adaylar = [], [], {}
    for r in kayit:
        pid, ad = r['urun_id'], r['urun_adi']
        kl = []
        if es.get(pid):
            d = os.path.join(kok, 'resmi', pid[:6]); os.makedirs(d, exist_ok=True)
            for i, u in enumerate(resmi.get(es[pid], [])):
                uzanti = os.path.splitext(u.split('?')[0])[1][:5] or '.jpg'
                isler.append((u, os.path.join(d, '%02d%s' % (i, uzanti))))
            kl.append('RESMI=' + d)
        a = set(sade(ad)) - marka_k
        puan = []
        for x in dermo:
            b = set(sade(x['baslik'])) - marka_k
            if a and b:
                puan.append((len(a & b) / len(a | b), x))
        puan.sort(key=lambda p: -p[0])
        adaylar[pid] = []
        for j, (p, x) in enumerate(puan[:2]):
            if p < 0.2 or not x['fotolar']:
                continue
            d = os.path.join(kok, 'dermo', '%s_%d' % (pid[:6], j)); os.makedirs(d, exist_ok=True)
            u = x['fotolar'].split()[0].replace('-K.', '-B.')
            isler.append((u, os.path.join(d, '00' + os.path.splitext(u)[1])))
            json.dump({'baslik': x['baslik'], 'adres': x['adres'], 'foto': u}, open(os.path.join(d, 'kaynak.json'), 'w', encoding='utf-8'), ensure_ascii=False)
            kl.append('D%d=%s' % (j, d))
            adaylar[pid].append(x['baslik'])
        satirlar.append([pid, ad] + kl)
    with cf.ThreadPoolExecutor(8) as ex:
        n = sum(ex.map(indir, isler))
    print('indirilen', n, '/', len(isler))
    cikti = os.path.join(kok, '..', '%s_galeri.csv' % re.sub(r'\W+', '', marka))
    w = csv.writer(io.open(cikti, 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['urun_id', 'ad', 'k1', 'k2', 'k3'])
    w.writerows(satirlar)
    json.dump(adaylar, open(os.path.join(kok, 'dermo_adaylari.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('->', os.path.normpath(cikti))


if __name__ == '__main__':
    main()
