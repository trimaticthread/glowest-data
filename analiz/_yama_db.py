# -*- coding: utf-8 -*-
"""Onay ekranina ve panele veritabani baglar.

Oylar simdiye kadar yalnizca tarayicinin localStorage'inda duruyordu:
cihaz degisince kayboluyordu ve disari aktarmadan bana ulasmiyordu.
Artik ayni oylar artifact veritabanina da yaziliyor -> hem cihazlar arasi
kaliyor hem ben okuyabiliyorum.

Mevcut localStorage oylari ilk acilista otomatik olarak buluta tasinir.
"""
import io

DB_JS = """
  /* ---- bulut kaydi: oylar veritabanina da yazilir ---- */
  var DB = null, dbZaman = null, dbDurum = document.createElement('span');
  dbDurum.className = 'durum'; dbDurum.style.opacity = '.75';
  dbDurum.textContent = 'yerel kayıt';
  var _hedef = document.getElementById('durum');
  if (_hedef && _hedef.parentNode) _hedef.parentNode.insertBefore(dbDurum, _hedef.nextSibling);

  function dbYaz(gecikme){
    if (!DB) return;
    clearTimeout(dbZaman);
    dbZaman = setTimeout(function(){
      var n = Object.keys(oy).length;
      DB.doc(DB_YOL).set({
        oylar: oy, adet: n, guncelleme: new Date().toISOString()
      }).then(function(){
        dbDurum.textContent = 'buluta kaydedildi · ' + n;
      }, function(){
        dbDurum.textContent = 'bulut yazilamadi, yerel kayit duruyor';
      });
    }, gecikme === 0 ? 0 : 900);
  }

  if (window.claude && claude.use) {
    claude.use('db').then(function(d){
      DB = d;
      if (!DB) { dbDurum.textContent = 'yerel kayıt (bulut kapalı)'; return; }
      DB.doc(DB_YOL).get().then(function(s){
        var uzak = (s && s.exists && s.data()) ? (s.data().oylar || {}) : null;
        var uzakN = uzak ? Object.keys(uzak).length : 0;
        var yerelN = Object.keys(oy).length;
        if (uzakN) {
          Object.keys(uzak).forEach(function(k){ oy[k] = uzak[k]; });
          kaydet();
          dbDurum.textContent = 'buluttan alındı · ' + Object.keys(oy).length;
          ciz();
          if (yerelN && Object.keys(oy).length > uzakN) dbYaz(0);
        } else if (yerelN) {
          dbDurum.textContent = 'buluta taşınıyor…';
          dbYaz(0);
        } else {
          dbDurum.textContent = 'buluta bağlı';
        }
      }, function(){ dbDurum.textContent = 'bulut okunamadı, yerel kayıt duruyor'; });
    }, function(){ dbDurum.textContent = 'yerel kayıt'; });
  }
"""


def yamala(yol, db_yol, oy_degisken, ciz_fn, anahtar_satir):
    s = io.open(yol, encoding='utf-8').read()
    if 'DB_YOL' in s:
        print('%s zaten yamali' % yol)
        return False
    js = DB_JS.replace('DB_YOL', "'" + db_yol + "'") \
              .replace('oy[', oy_degisken + '[') \
              .replace('oy)', oy_degisken + ')') \
              .replace('oy =', oy_degisken + ' =') \
              .replace('oy,', oy_degisken + ',') \
              .replace('ciz()', ciz_fn + '()')
    assert anahtar_satir in s, 'ankor bulunamadi: ' + anahtar_satir
    s = s.replace(anahtar_satir, js + '\n' + anahtar_satir)
    io.open(yol, 'w', encoding='utf-8').write(s)
    print('%s yamalandi (%s)' % (yol, db_yol))
    return True


if __name__ == '__main__':
    # onay ekrani: oylar 'oy' degiskeninde, cizim 'ciz'
    yamala('analiz/onay_sablon.html', 'kararlar/onay_ekrani', 'oy', 'ciz',
           "  document.getElementById('hepsiOnay').addEventListener('click'")
    # panel: oylar 'oylar' degiskeninde, cizim 'ciz'
    yamala('analiz/sablon.html', 'kararlar/panel', 'oylar', 'ciz',
           "  document.getElementById('gorevGit').addEventListener('click'")
