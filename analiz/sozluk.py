# -*- coding: utf-8 -*-
"""Ingilizce urun adi <-> Turkce magaza adi kopru sozlugu.

Gratis/Rossmann gibi TR magazalarda urun adlari Turkce yazili:
  "L'Oreal Age Perfect Golden Age Day Cream" -> "loreal paris yas uzmani altin
   yas gunduz kremi". Ortak kelime yok, eslesme cokuyor. Bu sozluk kopruyu kurar.
"""

# --- kavram = ayni anlama gelen kelimeler. Eslesmede kavram karsilastirilir ---
KAVRAM = {
    'gunduz':    ['day', 'gunduz', 'jour', 'daily'],
    'gece':      ['night', 'gece', 'nuit', 'midnight', 'overnight'],
    'goz':       ['eye', 'eyes', 'goz', 'yeux', 'contour'],
    'hafif':     ['light', 'hafif', 'legere', 'lightweight'],
    'zengin':    ['rich', 'riche', 'zengin', 'yogun'],
    'yogunbakim':['intense', 'intensive', 'yogun'],
    'mat':       ['matte', 'mat'],
    'renkli':    ['tinted', 'renkli', 'teinte'],
    'erkek':     ['men', 'erkek', 'homme'],
    'cocuk':     ['kids', 'kid', 'cocuk', 'baby', 'bebek', 'pediatrics', 'enfant'],
    'hassas':    ['sensitive', 'hassas', 'sensitif'],
    'kuru':      ['dry', 'kuru', 'seche'],
    'yagli':     ['oily', 'yagli', 'grasse'],
    'karma':     ['combination', 'karma', 'mixte'],
    'set':       ['set', 'kit', 'paketi', 'bundle', 'duo'],
    'mini':      ['mini', 'travel', 'seyahat', 'trial', 'sample'],
    'yedek':     ['refill', 'yedek', 'recharge'],
    'ped':       ['pad', 'pads', 'ped', 'pedi'],
    'stick':     ['stick', 'stik'],
    'sprey':     ['spray', 'sprey', 'mist', 'sis'],
    'vucut':     ['body', 'vucut', 'corps'],
    'altin':     ['gold', 'golden', 'altin'],
    'siyah':     ['black', 'siyah', 'noir'],
    'beyaz':     ['white', 'beyaz', 'blanc'],
    'gorunmez':  ['invisible', 'gorunmez'],
    'ileri':     ['advanced', 'ileri', 'forte', 'pro', 'max', 'plus'],
}

# --- genel kelime cevirileri (kavram degil, sadece kopru) ---
CEVIRI = {
    'wrinkle':      ['kirisiklik', 'kirisik'],
    'antiaging':    ['yaslanma', 'yas'],
    'aging':        ['yaslanma', 'yaslanmakarsiti'],
    'age':          ['yas'],
    'perfect':      ['uzmani', 'mukemmel'],
    'expert':       ['uzmani', 'uzman'],
    'firming':      ['sikilastirici', 'sikilastiran'],
    'lifting':      ['sikilastirici', 'lift'],
    'brightening':  ['aydinlatici', 'aydinlatan', 'parlaklik'],
    'radiance':     ['isilti', 'parlaklik', 'aydinlatici'],
    'glow':         ['isilti', 'parlaklik'],
    'moisturizing': ['nemlendirici', 'nemlendiren', 'nem'],
    'moisture':     ['nem', 'nemlendirici'],
    'hydrating':    ['nemlendirici', 'nem'],
    'hydra':        ['nem', 'nemlendirici'],
    'soothing':     ['yatistirici', 'sakinlestirici', 'dinginlestirici'],
    'calming':      ['yatistirici', 'sakinlestirici'],
    'repair':       ['onarici', 'onaran', 'yenileyici'],
    'repairing':    ['onarici', 'onaran'],
    'renewal':      ['yenileyici', 'yenileme'],
    'renewing':     ['yenileyici'],
    'regenerating': ['yenileyici', 'canlandirici'],
    'nourishing':   ['besleyici'],
    'protecting':   ['koruyucu'],
    'protection':   ['koruma', 'koruyucu'],
    'cleansing':    ['temizleyici', 'temizleme'],
    'purifying':    ['aritici', 'temizleyici'],
    'exfoliating':  ['peeling', 'arindirici'],
    'pore':         ['gozenek'],
    'poreless':     ['gozenek'],
    'blemish':      ['leke'],
    'spot':         ['leke'],
    'dark':         ['koyu', 'siyah'],
    'acne':         ['akne', 'sivilce'],
    'redness':      ['kizariklik'],
    'skin':         ['cilt'],
    'face':         ['yuz'],
    'facial':       ['yuz'],
    'hair':         ['sac'],
    'scalp':        ['sacderisi', 'sac'],
    'lip':          ['dudak'],
    'hand':         ['el'],
    'foot':         ['ayak'],
    'sun':          ['gunes'],
    'water':        ['su'],
    'micellar':     ['misel'],
    'clay':         ['kil'],
    'charcoal':     ['komur'],
    'honey':        ['bal'],
    'rice':         ['pirinc'],
    'green':        ['yesil'],
    'tea':          ['cay'],
    'rose':         ['gul'],
    'aloe':         ['aloe', 'aloevera'],
    'oil':          ['yag'],
    'milk':         ['sut'],
    'foam':         ['kopuk'],
    'powder':       ['toz', 'pudra'],
    'mask':         ['maske'],
    'serum':        ['serum'],
    'gel':          ['jel'],
    'cream':        ['krem', 'kremi'],
    'balm':         ['balm', 'balsam'],
    'toner':        ['tonik', 'tonigi'],
    'lotion':       ['losyon'],
    'essence':      ['esans', 'ozu'],
    'ampoule':      ['ampul'],
    'shampoo':      ['sampuan'],
    'conditioner':  ['sac kremi', 'krem'],
    'deodorant':    ['deodorant'],
    'peeling':      ['peeling'],
    'scrub':        ['peeling', 'ovucu'],
    'hyaluronic':   ['hyaluronik', 'hyaluron'],
    'vitamin':      ['vitamin', 'vitamini'],
    'collagen':     ['kolajen'],
    'retinol':      ['retinol'],
    'niacinamide':  ['niasinamid', 'niacinamide'],
    'ceramide':     ['seramid', 'ceramide'],
    'salicylic':    ['salisilik'],
    'glycolic':     ['glikolik'],
    'caffeine':     ['kafein'],
    'peptide':      ['peptit', 'peptid'],
    'snail':        ['salyangoz'],
    'mucin':        ['salyangoz', 'musin'],
    'centella':     ['centella', 'cica'],
    'panthenol':    ['pantenol'],
    'zinc':         ['cinko'],
    'sulfate':      ['sulfat'],
    'free':         ['icermez', 'siz', 'suz'],
    'daily':        ['gunluk'],
    'weekly':       ['haftalik'],
    'instant':      ['aninda'],
    'deep':         ['derin'],
    'fresh':        ['ferah', 'taze'],
    'cooling':      ['serinletici', 'sogutucu'],
    'warming':      ['isitici'],
    'complete':     ['komple', 'tam'],
    'total':        ['toplam', 'tam'],
    'multi':        ['coklu', 'cok'],
    'ultra':        ['ultra'],
    'super':        ['super'],
    'natural':      ['dogal'],
    'organic':      ['organik'],
    'sensitive':    ['hassas'],
    'barrier':      ['bariyer'],
    'solution':     ['solusyon', 'cozum'],
    'treatment':    ['bakim', 'bakimi'],
    'concentrate':  ['konsantre'],
    'booster':      ['guclendirici', 'booster'],
    'fluid':        ['fluid', 'akiskan'],
    'emulsion':     ['emulsiyon'],
    'mist':         ['sprey', 'sis'],
    'wash':         ['yikama', 'temizleyici'],
    'bar':          ['sabun', 'kalip'],
    'soap':         ['sabun'],
}

# kelime -> kavram anahtari
KELIME_KAVRAM = {}
for k, kws in KAVRAM.items():
    for w in kws:
        KELIME_KAVRAM[w] = k


def kavram(t):
    """Kelimenin kavram karsiligi (yoksa kelimenin kendisi)."""
    return KELIME_KAVRAM.get(t, t)


def esdeger(t):
    """Bir kelimenin kabul edilebilir tum yazimlari (TR + EN)."""
    out = {t}
    k = KELIME_KAVRAM.get(t)
    if k:
        out.update(KAVRAM[k])
    out.update(CEVIRI.get(t, []))
    # ters yon: turkce kelimeden ingilizceye
    for en, trs in CEVIRI.items():
        if t in trs:
            out.add(en)
            out.update(trs)
    return out
