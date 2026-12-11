# -*- coding: utf-8 -*-
"""DuckDuckGo gorsel aramasi - tarayiciya bagli olmayan ana kaynak.

Her sorgu icin once HTML sayfadan vqd anahtari alinir, sonra i.js ucundan
JSON gorsel listesi cekilir. Cikti gorsel_bulgu.txt bicimindedir:

    urun_id  url1 url2 url3

Adresler farkli alan adlarindan secilir; 23_gorsel_ekle.py sirayla dener,
ilk acilani alir. Boylece hotlink engelli siteler tek basina engel olmaz.

    python analiz/27_ddg.py [adet] [--yeniden]

--yeniden : gorsel_bulgu.txt'te olup indirilemeyenleri (gorsel_basarisiz)
            tekrar arar.
"""
import sys, os, io, json, re, time, random
import urllib.request, urllib.parse, http.cookiejar
import concurrent.futures as cf

BULGU = 'analiz/gorsel_bulgu.txt'
KUYRUK = 'analiz/kuyruk_ascii.json'
TAM = 'analiz/sorgular.json'
BASARISIZ = 'analiz/gorsel_basarisiz.json'

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36')
HTML_BAS = {'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml',
            'Accept-Language': 'en-US,en;q=0.9'}
JSON_BAS = {'User-Agent': UA, 'Accept': 'application/json, text/javascript, */*; q=0.01',
            'Accept-Language': 'en-US,en;q=0.9', 'Referer': 'https://duckduckgo.com/',
            'X-Requested-With': 'XMLHttpRequest', 'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors', 'Sec-Fetch-Site': 'same-origin'}

KOTU = re.compile(r'gstatic|favicon|/logo|sprite|placeholder|no[-_]image', re.I)
EN_AZ = 400


def opener():
    cj = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))


def cek(op, url, bas, timeout=20):
    r = urllib.request.Request(url, headers=bas)
    with op.open(r, timeout=timeout) as f:
        return f.read().decode('utf-8', 'replace')


def gorseller(q, op=None, kac=3):
    op = op or opener()
    h = cek(op, 'https://duckduckgo.com/?q=' + urllib.parse.quote(q) +
            '&iax=images&ia=images', HTML_BAS)
    m = re.search(r'vqd=([\d-]+)', h) or re.search(r'vqd="([^"]+)"', h)
    if not m:
        return []
    u = ('https://duckduckgo.com/i.js?l=us-en&o=json&q=' + urllib.parse.quote(q) +
         '&vqd=' + urllib.parse.quote(m.group(1)) + '&f=,,,&p=1')
    d = json.loads(cek(op, u, JSON_BAS))
    out, alan = [], set()
    for x in d.get('results', []):
        img = x.get('image') or ''
        if not img.startswith('http') or KOTU.search(img):
            continue
        if max(int(x.get('width') or 0), int(x.get('height') or 0)) < EN_AZ:
            continue
        d2 = img.split('/')[2]
        if d2 in alan:
            continue
        alan.add(d2)
        out.append(img)
        if len(out) >= kac:
            break
    return out


def yazilanlar():
    s = set()
    if os.path.exists(BULGU):
        for l in io.open(BULGU, encoding='utf-8'):
            p = l.split()
            if p:
                s.add(p[0][:8])
    return s


def main():
    argv = [a for a in sys.argv[1:] if not a.startswith('--')]
    yeniden = '--yeniden' in sys.argv
    adet = int(argv[0]) if argv else 60

    tum = json.load(open(KUYRUK))
    if yeniden:
        try:
            hedef = {x[:8] for x in json.load(open(BASARISIZ))}
        except Exception:
            hedef = set()
        kuyruk = [x for x in tum if x[0] in hedef][:adet]
        print('DDG yeniden arama: %d urun' % len(kuyruk))
    else:
        yaz = yazilanlar()
        kuyruk = [x for x in tum if x[0] not in yaz][:adet]
        print('DDG arama: %d urun' % len(kuyruk))
    if not kuyruk:
        return 0

    onek = {i[:8]: i for i in [x[0] for x in json.load(open(TAM, encoding='utf-8'))]}
    satirlar, bos, hata = [], [], 0


    def is_(t):
        pid, q = t
        try:
            time.sleep(random.uniform(4.0, 7.0))
            return pid, gorseller(q, opener()), ''
        except Exception as e:
            return pid, [], type(e).__name__

    with cf.ThreadPoolExecutor(1) as ex:
        for i, (pid, urls, hat) in enumerate(ex.map(is_, kuyruk), 1):
            if urls:
                t = onek.get(pid)
                if t:
                    satirlar.append('%s %s' % (t, ' '.join(urls)))
            elif hat:
                hata += 1
            else:
                bos.append(pid)
            if i % 25 == 0 or i == len(kuyruk):
                print('  %d/%d  bulunan %d  sonucsuz %d  hata %d'
                      % (i, len(kuyruk), len(satirlar), len(bos), hata))

    if satirlar:
        with io.open(BULGU, 'a', encoding='utf-8') as f:
            f.write('\n'.join(satirlar) + '\n')
    print('\nyazilan %d  sonucsuz %d  hata %d  -> %s'
          % (len(satirlar), len(bos), hata, BULGU))
    return 0


if __name__ == '__main__':
    sys.exit(main())
