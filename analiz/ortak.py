# -*- coding: utf-8 -*-
"""GlowGuide katalog araclari: normalizasyon, urun tipi, benzerlik."""
import re, json, csv, io, unicodedata
from collections import defaultdict

TR = str.maketrans({
    'ı':'i','İ':'i','ş':'s','Ş':'s','ğ':'g','Ğ':'g',
    'ü':'u','Ü':'u','ö':'o','Ö':'o','ç':'c','Ç':'c','â':'a','î':'i','û':'u',
})

def fold(s):
    """Turkce + aksan kat, kucuk harf."""
    if not s: return ''
    s = s.translate(TR).lower()
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return s

SIZE_RE   = re.compile(r'\b\d+[.,]?\d*\s?(ml|mls|gr|g|gram|oz|kg|l|adet|li|lu|x\d+)\b')
PCT_RE    = re.compile(r'(?:%\s?(\d+[.,]?\d*)|(\d+[.,]?\d*)\s?%)')
SPF_RE    = re.compile(r'spf\s?(\d+)')
PA_RE     = re.compile(r'pa\s?(\++)')
PAREN_RE  = re.compile(r'\([^)]*\)')

# duplicate tespitinde atilabilir "sus" kelimeler
NOISE = {
    'type','the','a','an','of','for','with','and','ve','ile','icin','new','yeni',
    'edition','ver','version','renewal','renewed','tr','kore','korean','original',
}

def pcts(s):
    """Metindeki yuzde degerleri (sirasiz kume)."""
    out=set()
    for a,b in PCT_RE.findall(s):
        v=(a or b).replace(',','.')
        try: out.add(round(float(v),2))
        except: pass
    return out

def spf(s):
    m=SPF_RE.search(s); return int(m.group(1)) if m else None

def tokens(s):
    return [t for t in re.split(r'[^a-z0-9]+', s) if t]

def clean_name(name, brand='', drop_paren=True, drop_size=True):
    """Ad -> karsilastirilabilir sade metin."""
    s = fold(name)
    if drop_paren: s = PAREN_RE.sub(' ', s)
    # yuzdeleri sabit forma getir: "%8" ve "8%" -> "8pct"
    s = PCT_RE.sub(lambda m: ' ' + (m.group(1) or m.group(2)).replace(',','.').rstrip('0').rstrip('.') + 'pct ', s)
    s = SPF_RE.sub(lambda m: ' spf'+m.group(1)+' ', s)
    s = PA_RE.sub(lambda m: ' pa'+str(len(m.group(1)))+' ', s)
    if drop_size: s = SIZE_RE.sub(' ', s)
    b = fold(brand)
    if b:
        for bt in [b] + b.split():
            if len(bt) >= 3:
                s = re.sub(r'\b'+re.escape(bt)+r'\b', ' ', s)
    s = re.sub(r'[^a-z0-9]+', ' ', s)
    return ' '.join(s.split())

def keyset(name, brand='', drop_noise=True):
    """Sirasiz token kumesi (duplicate anahtari)."""
    ts = tokens(clean_name(name, brand))
    if drop_noise: ts = [t for t in ts if t not in NOISE]
    return frozenset(ts)

def jaccard(a, b):
    if not a or not b: return 0.0
    return len(a & b) / len(a | b)

def containment(a, b):
    """Kucugun buyuk icinde erime orani."""
    if not a or not b: return 0.0
    return len(a & b) / min(len(a), len(b))

# ---------------- urun tipi sozlugu (TR + EN) ----------------
TYPES = {
    'serum':        ['serum','ampoule','ampul','ampoul'],
    'krem':         ['cream','creme','krem','krema','moisturizer','nemlendirici krem'],
    'goz':          ['eye','goz'],
    'tonik':        ['toner','tonik','tonic'],
    'esans':        ['essence','esans'],
    'temizleyici':  ['cleanser','cleansing','temizleyici','temizleme','yikama','wash','foam','kopuk','micellar','misel','makyaj temizleme'],
    'gunes':        ['sunscreen','suncream','sun cream','sun stick','sunstick','gunes','spf','sunblock','sun serum','sun gel','sun milk','sun fluid'],
    'maske':        ['mask','maske','sheet'],
    'peeling':      ['scrub','peeling','exfoliat','exfoliyan','peel'],
    'yag':          ['oil','yag'],
    'losyon':       ['lotion','losyon','milk','sut'],
    'jel':          ['gel','jel'],
    'balm':         ['balm','balsam','balsam'],
    'dudak':        ['lip','dudak'],
    'sampuan':      ['shampoo','sampuan'],
    'sac':          ['hair','sac','scalp','sacderi'],
    'stick':        ['stick'],
    'sprey':        ['spray','sprey','mist'],
    'su':           ['water','su ','h2o'],
    'pudra':        ['powder','pudra','toz'],
    'deodorant':    ['deodorant','antiperspirant'],
    'macun':        ['paste','macun'],
    'patch':        ['patch','band'],
    'bakim':        ['treatment','bakim','concentrate','konsantre','fluid','fluide','elixir','booster'],
    # katalog tamamen cilt bakimi; asagidakiler kaynakta cikarsa o urun bizim degil
    'makyaj':       ['fondoten','fond de teint','foundation','ruj','lipstick','maskara','mascara',
                     'rimel','allik','blush','far ','eyeshadow','oje','nail','kapatici','concealer',
                     'eyeliner','kas kalemi','bronzer','highlighter','aydinlatici pudra','makyaj bazi',
                     'primer','ten makyaji','likit fondoten'],
    'parfum':       ['parfum','perfume','edp','edt','eau de parfum','eau de toilette','koku suyu'],
}
# ayirici kelimeler: iki tarafta da ayni olmali
DISTINCT = ['kit','set','trial','mini','travel','seyahat','duo','refill','yedek','sample','deluxe','paketi','bundle']

def types_of(text):
    f = ' ' + fold(text) + ' '
    out = set()
    for t, kws in TYPES.items():
        for kw in kws:
            if kw in f:
                out.add(t); break
    return out

def distinct_of(text):
    f = ' ' + fold(text) + ' '
    return {d for d in DISTINCT if ' '+d in f}

# ---------------- veri yukleyiciler ----------------
def load_catalog(path='1-katalog-tum-urunler.json'):
    return json.load(open(path, encoding='utf-8'))

def load_csv(path='urunler.csv'):
    return list(csv.DictReader(io.open(path, encoding='utf-8-sig')))

def load_korendy(path='3-korendy-kaynak-listesi.json'):
    out=[]
    # errors='replace': tek bir bozuk bayt 14 MB'lik kaynagi
    # kullanilamaz hale getirmesin
    for line in open(path, encoding='utf-8', errors='replace'):
        line=line.strip()
        if line: out.extend(json.loads(line)['products'])
    return out

def load_gratis(path='4-gratis-urun-adresleri.xml'):
    import re as _re
    raw = open(path, encoding='utf-8', errors='replace').read()
    blocks = _re.findall(r'<url>(.*?)</url>', raw, _re.S)
    out=[]
    for b in blocks:
        loc = _re.search(r'<loc>(.*?)</loc>', b)
        img = _re.search(r'<image:loc>(.*?)</image:loc>', b)
        if not loc: continue
        url = loc.group(1)
        parts = url.rstrip('/').split('/')
        slug = parts[-1]
        kat  = parts[-2] if len(parts) > 2 else ''
        # baslik: son 3 yol parcasi. Marka sitelerinde urun serisi ust parcada
        # olabiliyor (/urunlerimiz/abcderm/h2o), tek parca yetmiyor.
        derin = [x for x in parts[3:] if x and not x.isdigit()][-3:]
        baslik = ' '.join(derin).rsplit('-p-', 1)[0]
        baslik = _re.sub(r'-[0-9a-f]{6,}$', '', baslik)
        baslik = _re.sub(r'\d{8,}', ' ', baslik).replace('-', ' ')
        out.append({'url':url, 'slug':slug, 'kategori':kat,
                    'image': img.group(1) if img else None,
                    'title': ' '.join(baslik.split())})
    return out
