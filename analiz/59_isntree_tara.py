# -*- coding: utf-8 -*-
"""Cafe24 kullanan resmi Kore marka sitesini urun numarasiyla tarar (isntree.com, frankly.co.kr ...).
    python analiz/59_isntree_tara.py [son_no=700] [alan=isntree.com] [ad=isntree]
-> kaynak/resmi_<ad>.json  [{no, ad, adres, ana, ek:[...]}]  (yalniz urun sayfasi olanlar)
"""
import sys, re, json, time, urllib.request, concurrent.futures as cf
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'}


ALAN = sys.argv[2] if len(sys.argv) > 2 else 'isntree.com'
AD = sys.argv[3] if len(sys.argv) > 3 else 'isntree'


def oku(no):
    u = 'https://%s/product/detail.html?product_no=%d' % (ALAN, no)
    for n in range(3):
        try:
            h = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode('utf-8', 'ignore')
            break
        except Exception:
            time.sleep(2 + 2 * n)
    else:
        return None
    h = h.replace('//' + ALAN.replace('www.', '') + '/web/', '//X/web/').replace('//www.' + ALAN.replace('www.', '') + '/web/', '//X/web/')
    t = re.search(r'og:title" content="([^"]+)', h)
    im = re.search(r'og:image" content="([^"]+)', h)
    if not t or not im or '/web/product/' not in im.group(1):
        return None
    ek = list(dict.fromkeys('https://' + ALAN + x[3:] for x in re.findall(r'//X/web/product/extra/big/[^"\'\s]+?\.(?:jpe?g|png|webp)', h)))
    ana = re.sub(r'^(https?:)?//X/', 'https://' + ALAN + '/', im.group(1))
    pn = re.search(r"product_name = '([^']+)'", h)   # bazi sitelerde og:title yalniz magaza adi
    ad = pn.group(1) if pn else re.sub(r'\s+-\s+[^-]*$', '', t.group(1)).strip()
    return {'no': no, 'ad': ad, 'adres': u, 'ana': ana, 'ek': ek[:6]}


son = int(sys.argv[1]) if len(sys.argv) > 1 else 700
with cf.ThreadPoolExecutor(4) as ex:
    R = [r for r in ex.map(oku, range(1, son + 1)) if r]
json.dump(R, open('kaynak/resmi_%s.json' % AD, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(R))
