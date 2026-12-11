# -*- coding: utf-8 -*-
"""incidecoder ikinci tur - sorguyu sadelestirerek dener.

Katalogdaki adlarin bir kismi 70 karakterde kesilmis ("... Age Transf"),
bir kismi da uzun pazarlama adi tasiyor. Ilk tur bunlari kaciriyor.
Burada sorgu kademeli olarak kisaltilir; ad eslesmesi yine sayi korumali
puanla dogrulanir, sadece esik biraz daha esnek.

    python analiz/30_inci_tur2.py [adet]
"""
import sys, os, io, json, time, random
import concurrent.futures as cf
sys.path.insert(0, 'analiz')

import importlib.util as _u
_s = _u.spec_from_file_location('inc1', os.path.join(os.path.dirname(__file__),
                                                     '28_incidecoder.py'))
inc1 = _u.module_from_spec(_s)
_s.loader.exec_module(inc1)

BULGU = inc1.BULGU
KUYRUK = inc1.KUYRUK
TAM = inc1.TAM
CIKTI = inc1.CIKTI


def varyantlar(q):
    t = q.split()
    v = [q]
    if len(t) > 3:
        v.append(' '.join(t[:-1]))          # kesik son kelimeyi at
    if len(t) > 6:
        v.append(' '.join(t[:6]))
    if len(t) > 4:
        v.append(' '.join(t[:4]))
    if len(t) > 2:
        v.append(' '.join(t[:3]))
    cikti, gor = [], set()
    for x in v:
        if x not in gor:
            gor.add(x)
            cikti.append(x)
    return cikti


def dene(q, esik=0.50):
    for v in varyantlar(q):
        try:
            r = inc1.bul(v, esik)
        except Exception:
            r = None
        if r:
            r['varyant'] = v
            return r
        time.sleep(random.uniform(0.15, 0.5))
    return None


def main():
    adet = int(sys.argv[1]) if len(sys.argv) > 1 else 250
    kuyruk = json.load(open(KUYRUK))[:adet]
    print('incidecoder 2. tur: %d urun' % len(kuyruk))
    if not kuyruk:
        return 0

    onek = {i[:8]: i for i in [x[0] for x in json.load(open(TAM, encoding='utf-8'))]}
    try:
        birikim = json.load(open(CIKTI, encoding='utf-8'))
    except Exception:
        birikim = {}

    satirlar, yok = [], 0

    def is_(t):
        pid, q = t
        time.sleep(random.uniform(0.2, 0.8))
        return pid, q, dene(q)

    with cf.ThreadPoolExecutor(4) as ex:
        for i, (pid, q, r) in enumerate(ex.map(is_, kuyruk), 1):
            tam = onek.get(pid)
            if r and tam:
                satirlar.append('%s %s' % (tam, r['foto']))
                birikim[tam] = dict(r, sorgu=q)
            else:
                yok += 1
            if i % 25 == 0 or i == len(kuyruk):
                print('  %d/%d  bulunan %d  eslesmeyen %d'
                      % (i, len(kuyruk), len(satirlar), yok))

    if satirlar:
        with io.open(BULGU, 'a', encoding='utf-8') as f:
            f.write('\n'.join(satirlar) + '\n')
    json.dump(birikim, open(CIKTI, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('\nyazilan %d  eslesmeyen %d  (toplam %d)'
          % (len(satirlar), yok, len(birikim)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
