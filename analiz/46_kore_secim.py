# -*- coding: utf-8 -*-
"""Kore markalari icin secim + bekleyenler dosyalarini yazar, sonra 38_teslim.py ile teslim eder.

    python analiz/46_kore_secim.py <Marka> <secim.txt>

secim.txt bolumleri:
  [sec]    <id6> G<gratis id>|K<korendy handle> <dosya no> [not]
  [kopya]  <id6> <asil id6> [not]
  [bekle]  <id6> <neden> || <ne gerekiyor>
Listede adi gecmeyen kayitlar "Turkiye'de satilmiyor" olarak bekleyenlere yazilir.
"""
import sys, os, io, csv, json, glob, re, subprocess, importlib.util


def main():
    marka, dosya = sys.argv[1], sys.argv[2]
    AD = {r['urun_id']: r['urun_adi'] for r in csv.DictReader(io.open('urunler.csv', encoding='utf-8-sig')) if r['marka'] == marka}
    ID = {k[:6]: k for k in AD}
    K = {x['handle']: x for x in json.load(open('kaynak/guncel_2026-10-19/korendy_products.json', encoding='utf-8'))['products']}
    spec = importlib.util.spec_from_file_location('m40', 'analiz/40_marka_kaynak.py')
    m40 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m40)
    MG = {re.sub(r'\W+', '-', loc.rstrip('/').split('/')[-1])[:70]: (mg, loc) for mg, loc, slug, imgs in m40.magazalar()}
    GA = {loc.split('-p-')[1]: loc for mg, loc, slug, imgs in m40.magazalar() if mg == 'Gratis' and '-p-' in loc}

    def gbaslik(gid):
        s = GA[gid].rstrip('/').split('/')[-1]
        s = re.sub(r'-p-\d+$', '', s).replace('-', ' ')
        return s[:1].upper() + s[1:]

    bolum, sec, kop, bek = None, [], [], []
    for l in io.open(dosya, encoding='utf-8'):
        l = l.rstrip('\n')
        if not l.strip() or l.startswith('#'):
            continue
        if l.startswith('['):
            bolum = l.strip('[] ')
            continue
        if bolum == 'sec':
            p = l.split(' ', 3)
            sec.append((p[0], p[1], p[2], p[3] if len(p) > 3 else ''))
        elif bolum == 'kopya':
            p = l.split(' ', 2)
            kop.append((p[0], p[1], p[2] if len(p) > 2 else ''))
        elif bolum == 'bekle':
            k, rest = l.split(' ', 1)
            n, g = rest.split('||')
            bek.append((k, n.strip(), g.strip()))
    rows = []
    for k, src, no, nt in sec:
        pid = ID[k]
        if src[0] == 'G':
            gid = src[1:]
            d = 'analiz/guncel/kore_gratis/' + gid
            f = (glob.glob('%s/%s_*' % (d, no)) or glob.glob('%s/%s*' % (d, no)))[0]
            rows.append([pid, AD[pid], gbaslik(gid), 'Gratis', f, GA[gid], nt])
        elif src[0] == 'A':   # A<etiket>: 44_kore_aday.py aday klasoru (analiz/guncel/<slug>/<id6>/<etiket>)
            et = src[1:]
            import unicodedata
            sl = re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', marka).encode('ascii', 'ignore').decode().lower()).strip('-')
            ad_ = json.load(open('analiz/guncel/%s/adaylar.json' % sl, encoding='utf-8'))[pid]['adaylar']
            a = [x for x in ad_ if x['etiket'] == et][0]
            f = glob.glob('analiz/guncel/%s/%s/%s/%s.*' % (sl, k, et, no))[0]
            mg = {'dermoeczanem': 'Dermoeczanem', 'narecza': 'Nar Ecza', 'dermolist': 'Dermolist', 'dermomarket': 'Dermomarket'}.get(a['magaza'], a['magaza'])
            rows.append([pid, AD[pid], a['baslik'][:1].upper() + a['baslik'][1:], mg, f, a['adres'], nt])
        elif src[0] == 'S':   # S<marka slug>/<handle>: markanin resmi Shopify sitesi (51_shopify_marka.py)
            ms, h = src[1:].split('/', 1)
            J = json.load(open('kaynak/resmi_shop/%s.json' % ms, encoding='utf-8'))
            x = [p for p in J['products'] if str(p['id']) == h][0]
            f = glob.glob('analiz/guncel/resmi_shop/%s/%s/%s.*' % (ms, h, no))[0]
            rows.append([pid, AD[pid], x['title'], 'Markanın resmi sitesi', f, J['site'] + '/products/' + x['handle'], nt])
        elif src[0] == 'O':   # O<klasor>@<meta json>: markanin resmi sitesi (analiz/guncel/<klasor>/<no>.*)
            kl, _, mj = src[1:].partition('@')
            meta = {r.get('kisa'): r for r in json.load(open(mj, encoding='utf-8'))}
            k2 = kl.split('/')[-1]
            f = glob.glob('analiz/guncel/%s/%s.*' % (kl, no))[0]
            rows.append([pid, AD[pid], meta[k2].get('baslik', ''), 'Markanın resmi sitesi', f, meta[k2]['adres'], nt])
        elif src[0] == 'T':   # T<kisa>: Trendyol resmi marka magazasi (analiz/guncel/kore_ty/<kisa>/<no>.jpg)
            kisa = src[1:]
            meta = json.load(open('analiz/guncel/kore_ty/meta.json', encoding='utf-8'))
            loc = meta[kisa]['adres']
            f = 'analiz/guncel/kore_ty/%s/%s.jpg' % (kisa, no)
            ad = re.sub(r'-p-\d+$', '', loc.rstrip('/').split('/')[-1]).replace('-', ' ')
            rows.append([pid, AD[pid], ad[:1].upper() + ad[1:], 'Trendyol (marka mağazası)', f, loc, nt])
        elif src[0] == 'F':   # F<yerel dosya>@<urun sayfasi>: elle indirilen fotograf; not = [kaynak] raftaki ad || not
            f, _, loc = src[1:].partition('@')   # kaynak yazilmazsa markanin resmi sitesi
            m = re.match(r'\[([^\]]+)\]\s*(.*)', nt)
            raf, _, n2 = (m.group(2) if m else nt).partition(' || ')
            rows.append([pid, AD[pid], raf, m.group(1) if m else 'Markanın resmi sitesi', f, loc, n2])
        elif src[0] == 'D':   # D<klasor>:[<id6>/]<ilan>_<foto>: 53_desen_galeri.py ilan fotografi (eczane / parfumeri)
            kl, _, ne = src[1:].partition(':')
            k2, _, ne = ne.rpartition('/')
            k2 = k2 or k
            il, ft = ne.split('_')
            a = [x for x in json.load(open('analiz/guncel/%s/ilanlar.json' % kl, encoding='utf-8'))[k2] if x['no'] == int(il)][0]
            f = glob.glob('analiz/guncel/%s/%s/%s_*/%s.*' % (kl, k2, il, ft))[0]
            mg = {'sevil': 'Sevil Parfümeri', 'dermoeczanem': 'Dermoeczanem', 'dermokozmetika': 'Dermokozmetika',
                  'dermomarket': 'Dermomarket', 'dermolist': 'Dermolist', 'narecza': 'Nar Ecza'}.get(a['magaza'], a['magaza'])
            ad = re.sub(r'(\.html|-\d{5,})$', '', a['adres'].rstrip('/').split('/')[-1]).replace('-', ' ')
            rows.append([pid, AD[pid], ad[:1].upper() + ad[1:], mg, f, a['adres'], nt])
        elif src[0] == 'I':   # I<marka slug>/<sira>: markanin resmi ikas sitesi (kaynak/resmi_shop/<slug>_ikas.json)
            ms, sira = src[1:].split('/', 1)
            x = json.load(open('kaynak/resmi_shop/%s_ikas.json' % ms, encoding='utf-8'))[int(sira)]
            f = glob.glob('analiz/guncel/resmi_shop/%s/%s/%s.*' % (ms, sira, no))[0]
            ad = x['adres'].rstrip('/').split('/')[-1].replace('-', ' ')
            rows.append([pid, AD[pid], ad[:1].upper() + ad[1:], 'Markanın resmi sitesi', f, x['adres'], nt])
        elif src[0] == 'M':   # M<kore_magaza klasoru>: Rossmann / eczane ilani
            kl = src[1:]
            mg, loc = MG[kl]
            f = glob.glob('analiz/guncel/kore_magaza/%s/%s.*' % (kl, no))[0]
            ad = re.sub(r'-p-[a-z0-9]+$', '', loc.rstrip('/').split('/')[-1]).replace('-', ' ')
            rows.append([pid, AD[pid], ad[:1].upper() + ad[1:], mg if mg in ('Rossmann',) else mg.capitalize(), f, loc, nt])
        else:
            h, _, yerel = src[1:].partition('@')   # K<handle>@<yerel dosya>: duzeltilmis fotograf
            h = h if h in K else [x for x in K if x.startswith(h)][0]
            f = yerel or glob.glob('analiz/guncel/kore_korendy/%s/%s.*' % (h[:60], no))[0]
            x = K[h]
            stok = any(v.get('available') for v in x['variants'])
            nt2 = nt if stok else (nt + '. ' if nt else '') + "Korendy'de şu an stokta yok"
            nt2 = (nt2 + '. ' if nt2 else '') + "Korendy fotoğraflarında ürünün üzerinde küçük, soluk 'korendy' filigranı olabilir"
            rows.append([pid, AD[pid], x['title'], 'Korendy', f, 'https://www.korendy.com.tr/products/' + h, nt2])
    sad = re.sub(r'[\/:*?"<>|_]+', '-', marka)
    yol = 'analiz/guncel/%s_secim.csv' % sad
    w = csv.writer(io.open(yol, 'w', encoding='utf-8-sig', newline=''))
    w.writerow(['urun_id', 'uygulamadaki_ad', 'raftaki_ad', 'kaynak', 'foto', 'urun_sayfasi', 'not'])
    w.writerows(rows)
    klasor = os.path.join('guncel-fotograflar', sad)
    os.makedirs(klasor, exist_ok=True)
    # dosya 38_teslim cagrilmadan kapanmali: acik kalirsa cikista tampon bosalir ve 38'in ekledigi kutulu kayitlari siler
    fb = io.open(os.path.join(klasor, '_bekleyenler.csv'), 'w', encoding='utf-8-sig', newline='')
    w = csv.writer(fb)
    w.writerow(['Uygulamadaki ad', 'Ürün kimliği', 'Neden bekliyor', 'Ne gerekiyor'])
    for k, n, g in bek:
        w.writerow([AD[ID[k]], ID[k], n, g])
    for k, a, nt in kop:
        teslim = ID[a] in {r[0] for r in rows}
        w.writerow([AD[ID[k]], ID[k], ('Aynı ürün: %s (%s)%s' % (AD[ID[a]], ID[a], ', fotoğrafı teslim edildi' if teslim else "; ikisi de Türkiye'de satılmıyor")), 'Kopya kararı'])
    kul = {r[0] for r in rows} | {ID[k] for k, _, _ in bek} | {ID[k] for k, _, _ in kop}
    yab = 0
    for p in sorted(AD, key=lambda p: AD[p]):
        if p not in kul:
            yab += 1
            w.writerow([AD[p], p, "Türkiye'de satılmıyor (Korendy, Gratis, Watsons, Rossmann ve eczanelerde yok)",
                        'Sonra markanın / o ülkenin resmi sitesinden'])
    fb.close()
    print('%s: teslim %d, bekleyen %d, kopya %d, Turkiye disi %d  (toplam %d)' % (marka, len(rows), len(bek), len(kop), yab, len(AD)))
    # secimin bir yolu yanlissa burada patlasin diye teslim ayni surecte
    subprocess.run([sys.executable, 'analiz/38_teslim.py', os.path.join('analiz', 'guncel', '%s_secim.csv' % sad)], check=True,
                   stdout=subprocess.DEVNULL)
    # 38_teslim marka klasor adini dosya adinin '_' oncesinden alir
    print('->', klasor)


if __name__ == '__main__':
    main()
