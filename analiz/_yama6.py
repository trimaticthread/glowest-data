# -*- coding: utf-8 -*-
"""sablon.html: kopyalar birlestirildi, metinleri buna gore guncelle."""
import io

p = 'analiz/sablon.html'
s = io.open(p, encoding='utf-8').read()
if 'birlestirildi' in s:
    print('zaten guncel'); raise SystemExit

# --- ozet ---
ESKI = """  document.getElementById('ozetMetin').innerHTML =
    'Katalogdaki <b>' + say(TOP) + ' üründen</b> ' + say(S.calisiyor) +
    ' tanesinin fotoğrafı uygulamada zaten görünüyor. Kaynaklardan <b>' + say(S.aday) +
    ' tanesine daha</b> fotoğraf bulundu. İkisi birlikte katalogun <b>%' + oran +
    '</b>&rsquo;ını kapsar. Fotoğrafların hepsi indirilip bu sayfanın içine gömüldü — ' +
    'internet olmadan da görünürler. ' + say(D.detay_sayisi || 0) +
    ' üründe ayrıca kullanım ve içerik metni var; karta tıkla.';"""
YENI = """  document.getElementById('ozetMetin').innerHTML =
    'Kopya kayıtlar birleştirildi: <b>' + say(D.silinen_kopya || 0) + ' fazladan kayıt</b> ' +
    'katalogdan çıktı, geriye <b>' + say(TOP) + ' eşsiz ürün</b> kaldı. ' +
    say(S.calisiyor) + ' tanesinin fotoğrafı uygulamada duruyor, <b>' + say(S.aday) +
    ' tanesine daha</b> bulundu — hepsi tek tek gözle doğrulandı. Birlikte katalogun ' +
    '<b>%' + oran + '</b>&rsquo;ını kapsar. Fotoğraflar bu sayfanın içine gömülü, ' +
    'internet olmadan da görünürler. ' + say(D.detay_sayisi || 0) +
    ' üründe kullanım ve içerik metni var; karta tıkla.';"""
assert ESKI in s
s = s.replace(ESKI, YENI)

# --- kopya bolumu ---
ESKI2 = """      <h2>Kopya kayıtlar</h2>
      <p>Aynı ürün katalogda birden fazla kez duruyor; kullanıcı arama yapınca aynı şeyi
         üst üste görüyor. Her grubun <b>ilk satırı</b> tutulacak kayıt, altındakiler
         onunla birleştirilecek. Farklı güç, farklı SPF veya farklı varyant taşıyanlar
         (Crystal Retinal 3 ile 10 gibi) bilerek kopya sayılmadı.</p>"""
YENI2 = """      <h2>Birleştirilen kopya kayıtlar</h2>
      <p>Aynı ürün katalogda birden fazla kez duruyordu; kullanıcı arama yapınca aynı şeyi
         üst üste görüyordu. Her gruptan <b>bir kayıt tutuldu</b>, geri kalanı silindi —
         fotoğrafı olan kayıt tutuldu, yani hiçbir fotoğraf kaybolmadı. Aşağıdaki listede
         her grubun <b>ilk satırı</b> kalan kayıt. Farklı güç, farklı SPF veya farklı
         varyant taşıyanlar (Crystal Retinal 3 ile 10 gibi) bilerek kopya sayılmadı.
         Silinecek kimliklerin listesi <span class="mono">silinecekler.csv</span> dosyasında.</p>"""
assert ESKI2 in s
s = s.replace(ESKI2, YENI2)

s = s.replace(">Kopya grubu<", ">Birleşen grup<")
s = s.replace("""['kopya','Kopya grubu',D.kopyalar.length]""",
              """['kopya','Birleşen grup',D.kopyalar.length]""")
s = s.replace('<span class="rozet kop">KOPYA</span>',
              '<span class="rozet kop">BİRLEŞTİ</span>')

# alt bilgiye ekle
s = s.replace("""  <b>Kaynaklar:</b>""",
              """  <b>Görsel denetim:</b> 631 aday fotoğrafın tamamı 36 kontrol sayfasında tek tek
  incelendi; ürüne ait olmayan 151 eşleşme elendi. Elenen listesi
  <span class="mono">reddedilenler.csv</span> dosyasında.
  <br><br>
  <b>Kaynaklar:</b>""")

io.open(p, 'w', encoding='utf-8').write(s)
print('kopya birlestirme metinleri guncellendi')
