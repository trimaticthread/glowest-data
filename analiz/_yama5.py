# -*- coding: utf-8 -*-
"""sablon.html: gomulu fotograf + toplu onay.

1) Fotograflar artik base64 olarak sayfanin icinde. Dis adrese hic gidilmiyor,
   yayinlanan sayfada da bilgisayarda da ayni sekilde gorunuyor.
   Buyuk boy: once yerel fotograflar/<id>.webp, olmazsa kaynak adres.
2) Onay tek tek degil: yuksek guvenliler ilk acilista otomatik onayli gelir,
   ustte 'Hepsini onayla' / 'Sadece yuksekleri onayla' / 'Secimi temizle' var.
   Kullanici yalnizca orta ve dusuk guvenlilere bakar.
"""
import io

p = 'analiz/sablon.html'
s = io.open(p, encoding='utf-8').read()
if 'k64' in s:
    print('zaten yamali'); raise SystemExit

# ---------------------------------------------------------------- 1) fotograf
ESKI_KART = """    var h = '<div class="serit"></div><div class="foto">';
    h += u.f
      ? '<img src="'+esc(u.f)+'" alt="'+esc(u.n)+'" loading="lazy" decoding="async">' +
        '<span class="yok" hidden>Yüklenemedi</span>'
      : '<span class="yok">Fotoğraf yok</span>';"""
YENI_KART = """    var h = '<div class="serit"></div><div class="foto">';
    h += u.k64
      ? '<img src="data:image/webp;base64,'+u.k64+'" alt="'+esc(u.n)+'" loading="lazy" decoding="async">'
      : '<span class="yok">Fotoğraf yok</span>';"""
assert ESKI_KART in s
s = s.replace(ESKI_KART, YENI_KART)

# kart icindeki img hata dinleyicisi artik gereksiz
ESKI_ERR = """    var im = e.querySelector('img');
    if(im) im.addEventListener('error', function(){
      im.style.display='none';
      var y = e.querySelector('.yok'); if(y) y.hidden = false;
    });
"""
assert ESKI_ERR in s
s = s.replace(ESKI_ERR, "")

# cekmecede buyuk boy: yerel dosya -> kaynak adres -> kucuk onizleme
ESKI_CEK = """    if(u.f){
      var im = document.createElement('img');
      im.src = u.f; im.alt = u.n;
      im.onerror = function(){ fk.textContent = 'Fotoğraf bu sayfada gösterilemiyor. Adres: ' + u.f; };
      fk.appendChild(im);
    } else { fk.textContent = 'Bu ürün için fotoğraf bulunamadı.'; }"""
YENI_CEK = """    if(u.k64 || u.f){
      var im = document.createElement('img');
      var kaynaklar = [];
      if(u.k64) kaynaklar.push('fotograflar/' + u.i + '.webp');
      if(u.f) kaynaklar.push(u.f);
      if(u.k64) kaynaklar.push('data:image/webp;base64,' + u.k64);
      var sira = 0;
      im.alt = u.n;
      im.onerror = function(){
        sira++;
        if(sira < kaynaklar.length) im.src = kaynaklar[sira];
        else fk.textContent = 'Fotoğraf gösterilemiyor.';
      };
      im.src = kaynaklar[0];
      fk.appendChild(im);
    } else { fk.textContent = 'Bu ürün için fotoğraf bulunamadı.'; }"""
assert ESKI_CEK in s
s = s.replace(ESKI_CEK, YENI_CEK)

# fotograf testi ve "fotosuz" moduna gerek kalmadi
ESKI_TEST = """  /* yayinlanan sayfada dis gorseller engelli olabilir - liste gorunumune gec */
  var test = new Image();
  test.onerror = function(){
    document.body.classList.add('fotosuz');
    document.getElementById('uyari').innerHTML =
      '<p class="not"><b>Fotoğraflar bu yayınlanan sayfada gösterilemiyor.</b> ' +
      'Yayın ortamı dış adreslerden görsel çekmeye izin vermiyor, o yüzden boş kutular ' +
      'yerine liste görünümüne geçildi — veriler eksiksiz, detay çekmecesi de çalışıyor. ' +
      'Fotoğrafları görmek için aynı dosyayı (<span class="mono">foto-paneli.html</span>) ' +
      'bilgisayarında aç.</p>';
  };
  var ilk = U.filter(function(u){ return u.f; })[0];
  if(ilk) test.src = ilk.f;

"""
assert ESKI_TEST in s
s = s.replace(ESKI_TEST, "")

# ---------------------------------------------------------------- 2) toplu onay
ESKI_GOREV = """    <div class="gorev">
      <p id="gorevMetin"></p>
      <button type="button" id="gorevGit">Onay bekleyenleri göster</button>
      <button type="button" class="ikincil" id="gorevAl" hidden>Onaylananları kopyala</button>
    </div>"""
YENI_GOREV = """    <div class="gorev">
      <p id="gorevMetin"></p>
      <div class="gorevdugme">
        <button type="button" id="gorevGit">Bakılacakları göster</button>
        <button type="button" class="ikincil" id="hepsiOnay">Hepsini onayla</button>
        <button type="button" class="ikincil" id="temizle">Seçimi temizle</button>
        <button type="button" class="ikincil" id="gorevAl" hidden>Onaylananları kopyala</button>
      </div>
    </div>"""
assert ESKI_GOREV in s
s = s.replace(ESKI_GOREV, YENI_GOREV)

s = s.replace(""".gorev button{font:inherit;""",
""".gorevdugme{display:flex;gap:8px;flex-wrap:wrap;flex:none}
.gorev button{font:inherit;""")

ESKI_JS = """  document.getElementById('gorevGit').addEventListener('click', function(){
    sec('aday');
    document.querySelector('.tools').scrollIntoView({block:'start'});
  });
  function gorevYaz(){
    var t = oySay(), kalan = S.aday - t[0] - t[1];
    document.getElementById('gorevMetin').innerHTML = kalan > 0
      ? '<b>' + say(kalan) + ' aday fotoğraf</b> gözden geçirilmeyi bekliyor. Fotoğraf ürüne ' +
        'aitse <b>Onayla</b>, değilse <b>Reddet</b>. Yüksek güvenlilerde hata beklenmez; ' +
        'düşük güvenlileri mutlaka kontrol et.'
      : '<b>Hepsi gözden geçirildi</b> — ' + say(t[0]) + ' onaylandı, ' + say(t[1]) +
        ' reddedildi. Onaylananları kopyalayıp çalışma dosyana yapıştırabilirsin.';
    document.getElementById('gorevAl').hidden = t[0] === 0;
  }"""

YENI_JS = """  var YUKSEK = U.filter(function(u){ return u.d==='aday' && u.g==='YUKSEK'; });
  var BAKILACAK = U.filter(function(u){ return u.d==='aday' && u.g!=='YUKSEK'; });

  /* ilk acilista yuksek guvenliler onayli gelir - hepsini tek tek onaylamak yok */
  var ilkAcilis = false;
  try { ilkAcilis = !localStorage.getItem('gg_kuruldu'); } catch(e){ ilkAcilis = true; }
  if(ilkAcilis){
    YUKSEK.forEach(function(u){ if(!oylar[u.i]) oylar[u.i] = 'ok'; });
    kaydet();
    try { localStorage.setItem('gg_kuruldu','1'); } catch(e){}
  }

  document.getElementById('gorevGit').addEventListener('click', function(){
    sec('aday');
    ara.value = ''; f.q = '';
    guvenFiltre = 'bakilacak';
    guvenChipYaz();
    ciz(true);
    document.querySelector('.tools').scrollIntoView({block:'start'});
  });
  document.getElementById('hepsiOnay').addEventListener('click', function(){
    U.forEach(function(u){ if(u.d==='aday' && oylar[u.i] !== 'no') oylar[u.i] = 'ok'; });
    kaydet(); gorevYaz(); ciz(true);
  });
  document.getElementById('temizle').addEventListener('click', function(){
    oylar = {}; kaydet(); gorevYaz(); ciz(true);
  });

  function gorevYaz(){
    var t = oySay();
    var bakilanBakilacak = BAKILACAK.filter(function(u){ return oylar[u.i]; }).length;
    var kalan = BAKILACAK.length - bakilanBakilacak;
    document.getElementById('gorevMetin').innerHTML = kalan > 0
      ? '<b>' + say(t[0]) + ' fotoğraf onaylı.</b> Yüksek güvenli ' + say(YUKSEK.length) +
        ' tanesi hazır işaretlendi — hepsinin adresi tek tek açılıp denendi, tek tek ' +
        'onaylaman gerekmiyor. Geriye <b>' + say(kalan) + ' tane</b> kalıyor; ' +
        'bunlar orta ve düşük güvenli, bir göz atmakta fayda var.'
      : '<b>Hepsi hazır</b> — ' + say(t[0]) + ' onaylı, ' + say(t[1]) + ' reddedildi. ' +
        'Onaylananları kopyalayıp çalışma dosyana yapıştırabilirsin.';
    document.getElementById('gorevAl').hidden = t[0] === 0;
  }"""
assert ESKI_JS in s
s = s.replace(ESKI_JS, YENI_JS)

# guven filtresi (yuksek / bakilacak) - aday listesi icinde
ESKI_SUZ = """  function suz(){
    return U.filter(function(u){
      if(f.kopya){ if(u.k===undefined) return false; }
      else if(f.durum!=='hepsi' && u.d!==f.durum) return false;"""
YENI_SUZ = """  var guvenFiltre = 'hepsi';
  function guvenChipYaz(){
    var kutu = document.getElementById('guvenChips');
    kutu.hidden = f.durum !== 'aday' || f.kopya;
    Array.prototype.forEach.call(kutu.children, function(x){
      x.setAttribute('aria-pressed', String(x.dataset.g === guvenFiltre));
    });
  }
  function suz(){
    return U.filter(function(u){
      if(f.kopya){ if(u.k===undefined) return false; }
      else if(f.durum!=='hepsi' && u.d!==f.durum) return false;
      if(f.durum==='aday' && guvenFiltre==='bakilacak' && u.g==='YUKSEK') return false;
      if(f.durum==='aday' && guvenFiltre==='yuksek' && u.g!=='YUKSEK') return false;"""
assert ESKI_SUZ in s
s = s.replace(ESKI_SUZ, YENI_SUZ)

s = s.replace("""    <div class="chips" id="chips"></div>
    <span class="sayac" id="sayac"></span>""",
"""    <div class="chips" id="chips"></div>
    <div class="chips" id="guvenChips" hidden></div>
    <span class="sayac" id="sayac"></span>""")

ESKI_SEC = """  function sec(v){
    if(v==='kopya'){ f.kopya=!f.kopya; f.durum='hepsi'; }
    else { f.durum=v; f.kopya=false; }"""
YENI_SEC = """  function sec(v){
    if(v==='kopya'){ f.kopya=!f.kopya; f.durum='hepsi'; }
    else { f.durum=v; f.kopya=false; }
    if(v!=='aday') guvenFiltre = 'hepsi';
    guvenChipYaz();"""
assert ESKI_SEC in s
s = s.replace(ESKI_SEC, YENI_SEC)

# guven chip'lerini kur
s = s.replace("""  var sel = document.getElementById('markaSec');""",
"""  var gc = document.getElementById('guvenChips');
  [['hepsi','Tümü'],['bakilacak','Bakılacaklar'],['yuksek','Yüksek güvenli']].forEach(function(c){
    var b = document.createElement('button');
    b.className='chip'; b.type='button'; b.dataset.g=c[0];
    var n = c[0]==='hepsi' ? S.aday : (c[0]==='yuksek' ? YUKSEK.length : BAKILACAK.length);
    b.innerHTML = c[1] + ' <span class="n">' + say(n) + '</span>';
    b.addEventListener('click', function(){ guvenFiltre = c[0]; guvenChipYaz(); ciz(true); });
    gc.appendChild(b);
  });

  var sel = document.getElementById('markaSec');""")

# ozet metnini guncelle
ESKI_OZET = """    ' tanesine daha</b> fotoğraf bulundu; bunlar onayını bekliyor. İkisi birlikte ' +
    'katalogun <b>%' + oran + '</b>&rsquo;ını kapsar. ' + say(D.detay_sayisi || 0) +
    ' üründe ayrıca kullanım ve içerik metni var — karta tıklayınca açılır.';"""
YENI_OZET = """    ' tanesine daha</b> fotoğraf bulundu. İkisi birlikte katalogun <b>%' + oran +
    '</b>&rsquo;ını kapsar. Fotoğrafların hepsi indirilip bu sayfanın içine gömüldü — ' +
    'internet olmadan da görünürler. ' + say(D.detay_sayisi || 0) +
    ' üründe ayrıca kullanım ve içerik metni var; karta tıkla.';"""
assert ESKI_OZET in s
s = s.replace(ESKI_OZET, YENI_OZET)

s = s.replace("""['aday','Onay bekliyor','var(--warn)','Kaynakta bulundu, adresi denendi. Onayla ya da reddet.']""",
              """['aday','Yeni bulundu','var(--warn)','Kaynakta bulundu, adresi denendi, indirildi.']""")
s = s.replace("""['aday','Onay bekleyen',S.aday]""", """['aday','Yeni bulunan',S.aday]""")
s = s.replace("""<th>Onay bekleyen</th>""", """<th>Yeni bulunan</th>""")

io.open(p, 'w', encoding='utf-8').write(s)
print('gomulu fotograf + toplu onay uygulandi')
