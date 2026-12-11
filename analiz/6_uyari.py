# -*- coding: utf-8 -*-
"""INCI listesinden 'kime uygun / neye dikkat' etiketleri uretir.

Tamamen kural tablosu - calisma aninda hicbir servise gitmez, ucret dogurmaz.
Cikti detaylar.json icine 'etiket' ve 'dikkat' alanlari olarak yazilir.

NOT: bunlar bilgilendirme amaclidir, tibbi tavsiye degildir. Uygulamada
     kartin altina bu notu koy.
"""
import sys, json, re
sys.path.insert(0, 'analiz')
from ortak import fold

# --- bilesen -> (etiket tipi, metin) -----------------------------------------
# 'iyi'    : bu cilt tipine uygun
# 'dikkat' : bu durumda dikkatli kullanilmali
KURALLAR = [
    # (regex, tip, kim, metin)
    (r'\b(retinol|retinal|retinaldehyde|retinyl (palmitate|propionate)|adapalene|tretinoin)\b',
     'dikkat', 'Hamilelik ve emzirme',
     'Retinoid iceriyor. Hamilelik ve emzirme doneminde kullanilmasi onerilmez; hekime danisin.'),
    (r'\b(retinol|retinal|retinaldehyde|adapalene)\b',
     'dikkat', 'Gunes hassasiyeti',
     'Retinoid gunes hassasiyetini artirir. Gunduz mutlaka gunes koruyucu kullanin, urunu aksam uygulayin.'),
    (r'\b(glycolic|lactic|mandelic|malic|tartaric) acid\b',
     'dikkat', 'Hassas cilt',
     'AHA iceriyor. Ilk kullanimda haftada 1-2 gunle baslayin; gunduz gunes koruyucu sart.'),
    (r'\bsalicylic acid\b',
     'dikkat', 'Hamilelik',
     'Salisilik asit iceriyor. Hamilelikte genis alanda ve yuksek derisimde kullanimi icin hekime danisin.'),
    (r'\bbenzoyl peroxide\b',
     'dikkat', 'Kumas ve sac',
     'Benzoil peroksit kumasi ve saci agartabilir. Beyaz havlu ve yastik kilifi tercih edin.'),
    (r'\bhydroquinone\b',
     'dikkat', 'Recete',
     'Hidrokinon iceriyor. Turkiye\'de kozmetikte sinirlidir, hekim kontrolunde kullanilmalidir.'),
    (r'\b(parfum|fragrance)\b',
     'dikkat', 'Parfum hassasiyeti',
     'Parfum iceriyor. Parfum alerjisi olanlar ve cok hassas ciltler icin uygun olmayabilir.'),
    (r'\b(limonene|linalool|citronellol|geraniol|eugenol|coumarin|citral)\b',
     'dikkat', 'Alerjen koku bileseni',
     'AB listesinde bildirimi zorunlu koku alerjeni iceriyor. Hassas ciltte tahrise yol acabilir.'),
    (r'\b(alcohol denat|sd alcohol|ethanol)\b',
     'dikkat', 'Kuru cilt',
     'Denatüre alkol iceriyor. Cok kuru ve hassas ciltlerde kuruluk hissini artirabilir.'),
    (r'\b(lavandula|melaleuca|mentha|citrus \w+ (peel )?oil|eucalyptus|rosmarinus) \w*\s*oil\b',
     'dikkat', 'Ucucu yag',
     'Ucucu bitkisel yag iceriyor. Hassas ve reaktif ciltlerde tahris yapabilir.'),
    (r'\b(cocos nucifera oil|isopropyl myristate|myristyl myristate|isopropyl palmitate|'
     r'laureth-4|oleth-3)\b',
     'dikkat', 'Akneye egilimli cilt',
     'Gozenek tikayici olarak bilinen bilesen iceriyor. Akneye egilimli ciltte dikkatli kullanin.'),
    (r'\b(sodium lauryl sulfate|sodium laureth sulfate|ammonium lauryl sulfate)\b',
     'dikkat', 'Kuru ve hassas cilt',
     'Sulfat bazli yuzey aktif iceriyor. Kuru ve hassas ciltte cilt bariyerini zorlayabilir.'),
    (r'\b(avobenzone|octocrylene|oxybenzone|homosalate|octinoxate|ethylhexyl methoxycinnamate)\b',
     'dikkat', 'Kimyasal filtre',
     'Kimyasal gunes filtresi iceriyor. Cok hassas ciltler mineral filtreli urunleri tercih edebilir.'),
    (r'\b(ascorbic acid|l-ascorbic)\b',
     'dikkat', 'Ilk kullanim',
     'Saf C vitamini iceriyor. Ilk kullanimda karincalanma olabilir; dusuk derisimden baslayin.'),

    # --- olumlu etiketler ---
    (r'\b(niacinamide)\b', 'iyi', 'Gozenek ve leke',
     'Niasinamid iceriyor - gozenek gorunumu ve leke icin calisilmis bilesen.'),
    (r'\b(sodium hyaluronate|hyaluronic acid|glycerin|betaine|panthenol)\b', 'iyi', 'Kuru cilt',
     'Nem tutucu bilesenler iceriyor - kuru ciltte nem dengesini destekler.'),
    (r'\b(ceramide|cholesterol|phytosphingosine)\b', 'iyi', 'Bariyeri zayif cilt',
     'Seramid grubu iceriyor - cilt bariyerini destekleyen bilesen.'),
    (r'\b(centella|madecassoside|asiaticoside|allantoin|bisabolol|panthenol)\b', 'iyi', 'Hassas cilt',
     'Yatistirici bilesenler iceriyor - hassas ve kizarikliga egilimli ciltte tercih edilir.'),
    (r'\b(zinc oxide|titanium dioxide)\b', 'iyi', 'Hassas cilt',
     'Mineral gunes filtresi - hassas ciltler ve cocuklar icin genelde daha iyi tolere edilir.'),
    (r'\b(zinc pca|salicylic acid|tea tree|melaleuca)\b', 'iyi', 'Yagli cilt',
     'Yagli ve akneye egilimli cilt icin calisilmis bilesen iceriyor.'),
    (r'\b(arbutin|tranexamic|kojic|azelaic|ascorbyl|ethyl ascorbic)\b', 'iyi', 'Leke',
     'Leke gorunumune yonelik bilesen iceriyor.'),
    (r'\b(peptide|matrixyl|palmitoyl tri|palmitoyl tetra|copper tripeptide|adenosine)\b',
     'iyi', 'Yaslanma karsiti',
     'Peptit grubu iceriyor - ince cizgi gorunumu icin calisilmis bilesen.'),
]

DERLI = [(re.compile(r, re.I), t, k, m) for r, t, k, m in KURALLAR]

FERAGAT = ('Bu bilgiler urun icerik listesinden otomatik uretilmistir, '
           'bilgilendirme amaclidir ve tibbi tavsiye yerine gecmez. '
           'Cilt hastaligi, gebelik veya ilac kullanimi durumunda hekiminize danisin.')


def etiketle(icindekiler):
    if not icindekiler:
        return [], []
    metin = ', '.join(icindekiler)
    iyi, dikkat = [], []
    for rx, tip, kim, mesaj in DERLI:
        if rx.search(metin):
            (iyi if tip == 'iyi' else dikkat).append({'kim': kim, 'mesaj': mesaj})
    # ayni 'kim' basligindan bir tane
    def tekille(lst):
        gor, out = set(), []
        for x in lst:
            if x['kim'] in gor:
                continue
            gor.add(x['kim'])
            out.append(x)
        return out
    return tekille(iyi), tekille(dikkat)


def main():
    yol = 'analiz/detaylar.json'
    d = json.load(open(yol, encoding='utf-8'))
    n_i = n_d = 0
    for pid, x in d.items():
        iyi, dikkat = etiketle(x.get('icindekiler') or [])
        x['uygun'] = iyi
        x['dikkat'] = dikkat
        x['feragat'] = FERAGAT
        n_i += bool(iyi)
        n_d += bool(dikkat)
    json.dump(d, open(yol, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    print('detayli urun            : %d' % len(d))
    print('  "kime uygun" etiketi  : %d' % n_i)
    print('  "dikkat" uyarisi      : %d' % n_d)
    from collections import Counter
    c = Counter()
    for x in d.values():
        for e in x['uygun'] + x['dikkat']:
            c[e['kim']] += 1
    print('\nen sik etiketler:')
    for k, v in c.most_common(12):
        print('   %-24s %4d' % (k, v))
    print('\n-> %s guncellendi' % yol)


if __name__ == '__main__':
    main()
