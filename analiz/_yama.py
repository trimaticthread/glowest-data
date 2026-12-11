# -*- coding: utf-8 -*-
"""sablon.html'e detay cekmecesi ekler (tek seferlik yama)."""
import io

t = 'analiz/sablon.html'
h = io.open(t, encoding='utf-8').read()
if 'cekmece' in h:
    print('zaten eklenmis'); raise SystemExit

CSS = '''/* ---------- detay cekmecesi ---------- */
.perde{position:fixed;inset:0;z-index:40;background:rgba(9,14,15,.55);display:flex;justify-content:flex-end}
.perde[hidden]{display:none!important}
.cekmece{background:var(--surface);width:min(560px,100%);height:100%;overflow-y:auto;border-left:1px solid var(--line)}
.cek-ust{position:sticky;top:0;background:var(--surface);border-bottom:1px solid var(--line);
  padding:14px 20px;display:flex;gap:14px;align-items:flex-start;z-index:2}
.cek-ust .kapat{margin-left:auto;font:inherit;font-size:20px;line-height:1;padding:4px 10px;
  border:1px solid var(--line);border-radius:7px;background:var(--surface);color:var(--ink-2);cursor:pointer;flex:none}
.cek-ust .kapat:hover{border-color:var(--crit);color:var(--crit)}
.cek-govde{padding:20px}
.cek-foto{background:var(--sunken);border-radius:var(--r);aspect-ratio:16/11;display:flex;
  align-items:center;justify-content:center;padding:18px;margin-bottom:18px}
.cek-foto img{max-width:100%;max-height:100%;object-fit:contain}
.cek-baslik{font-family:Archivo,sans-serif;font-size:19px;font-weight:700;letter-spacing:-.015em;line-height:1.25}
.cek-alt{color:var(--ink-2);font-size:13px;margin-top:3px}
.cek-bol{margin-top:22px}
.cek-bol h3{font-family:"IBM Plex Mono",monospace;font-size:10.5px;letter-spacing:.13em;
  text-transform:uppercase;color:var(--ink-3);font-weight:500;margin-bottom:8px}
.cek-bol p{margin:0;font-size:13.5px;line-height:1.6;color:var(--ink)}
.cek-bol ul{margin:0;padding-left:18px;font-size:13.5px;line-height:1.65}
.etiketler{display:flex;flex-direction:column;gap:8px}
.etiket{display:flex;gap:10px;padding:10px 12px;border-radius:8px;font-size:12.8px;
  line-height:1.5;border-left:3px solid transparent}
.etiket.iyi{background:var(--ok-soft);border-left-color:var(--ok)}
.etiket.dikkat{background:var(--warn-soft);border-left-color:var(--warn)}
.etiket b{flex:none;min-width:118px;font-weight:600}
.etiket.iyi b{color:var(--ok)}
.etiket.dikkat b{color:var(--warn)}
.inci{font-family:"IBM Plex Mono",monospace;font-size:11px;line-height:1.75;color:var(--ink-2);
  background:var(--sunken);border-radius:8px;padding:11px 13px;max-height:170px;overflow-y:auto}
.feragat{margin-top:20px;font-size:11.5px;line-height:1.55;color:var(--ink-3);
  border-top:1px solid var(--line-soft);padding-top:13px}
.yokdetay{background:var(--sunken);border-radius:var(--r);padding:16px;font-size:13px;color:var(--ink-2)}
.kart.tiklanir{cursor:pointer}
.kart.tiklanir:hover{border-color:var(--accent)}
'''
h = h.replace('footer{border-top:1px solid var(--line)', CSS + 'footer{border-top:1px solid var(--line)')

ISKELET = '''<div class="perde" id="perde" hidden>
  <aside class="cekmece" role="dialog" aria-modal="true" aria-labelledby="cekAd">
    <div class="cek-ust">
      <div>
        <div class="eyebrow" id="cekMarka"></div>
        <div class="cek-baslik" id="cekAd"></div>
        <div class="cek-alt" id="cekAlt"></div>
      </div>
      <button class="kapat" type="button" id="cekKapat" aria-label="Kapat">&times;</button>
    </div>
    <div class="cek-govde" id="cekGovde"></div>
  </aside>
</div>

<footer class="wrap">'''
h = h.replace('<footer class="wrap">', ISKELET)

ESKI_OY = """    if(u.d==='aday'){
      e.querySelector('.evet').addEventListener('click', function(){ oy(e,u,'ok'); });
      e.querySelector('.hayir').addEventListener('click', function(){ oy(e,u,'no'); });
    }
    return e;"""
YENI_OY = """    if(u.d==='aday'){
      e.querySelector('.evet').addEventListener('click', function(ev){ ev.stopPropagation(); oy(e,u,'ok'); });
      e.querySelector('.hayir').addEventListener('click', function(ev){ ev.stopPropagation(); oy(e,u,'no'); });
    }
    e.classList.add('tiklanir');
    e.tabIndex = 0;
    e.addEventListener('click', function(){ ac(u); });
    e.addEventListener('keydown', function(ev){
      if(ev.key==='Enter'||ev.key===' '){ ev.preventDefault(); ac(u); }
    });
    return e;"""
assert ESKI_OY in h
h = h.replace(ESKI_OY, YENI_OY)

JS = """  /* ---- detay cekmecesi ---- */
  var perde=document.getElementById('perde'), sonOdak=null;
  function bol(baslik, ic){ return '<div class="cek-bol"><h3>'+baslik+'</h3>'+ic+'</div>'; }
  function fotoKutu(u){
    if(!u.f) return '<div class="cek-foto"><span class="yok">Fotoğraf yok</span></div>';
    var d=document.createElement('div'); d.className='cek-foto';
    var i=document.createElement('img'); i.src=u.f; i.alt=u.n;
    i.onerror=function(){ d.textContent='Fotoğraf yüklenemedi'; };
    d.appendChild(i); return d;
  }
  function ac(u){
    sonOdak = document.activeElement;
    var D = u.D;
    document.getElementById('cekMarka').textContent = u.m;
    document.getElementById('cekAd').textContent = (D && D.ad) ? D.ad : u.n;
    var alt = [];
    if(D && D.boyut) alt.push(D.boyut);
    if(u.d==='calisiyor') alt.push('fotoğrafı uygulamada');
    else if(u.d==='aday') alt.push('aday fotoğraf · '+String(u.g||'').toLowerCase()+' güven · '+(u.s||''));
    else alt.push('fotoğraf bulunamadı');
    document.getElementById('cekAlt').textContent = alt.join(' · ');

    var g = '';
    if(!D){
      g += '<div class="yokdetay"><b>Detay metni henüz yok.</b><br>Bu ürünün açıklaması, ' +
           'kullanımı ve içeriği bir kaynağa bağlanmadı. Kaynak indirildiğinde bu alan kendiliğinden dolar.</div>';
    } else {
      if(D.ozet) g += bol('Ne için', '<p>'+esc(D.ozet)+'</p>');
      else if(D.aciklama) g += bol('Ne için', '<p>'+esc(D.aciklama.slice(0,420))+'</p>');
      if(D.ozellik && D.ozellik.length)
        g += bol('Öne çıkanlar', '<ul>'+D.ozellik.map(function(o){return '<li>'+esc(o)+'</li>';}).join('')+'</ul>');
      if(D.kullanim) g += bol('Nasıl kullanılır', '<p>'+esc(D.kullanim)+'</p>');
      if(D.uygun && D.uygun.length)
        g += bol('Kime uygun', '<div class="etiketler">' + D.uygun.map(function(e){
          return '<div class="etiket iyi"><b>'+esc(e.kim)+'</b><span>'+esc(e.mesaj)+'</span></div>'; }).join('') + '</div>');
      if(D.dikkat && D.dikkat.length)
        g += bol('Neye dikkat', '<div class="etiketler">' + D.dikkat.map(function(e){
          return '<div class="etiket dikkat"><b>'+esc(e.kim)+'</b><span>'+esc(e.mesaj)+'</span></div>'; }).join('') + '</div>');
      if(D.inci && D.inci.length)
        g += bol('İçindekiler ('+D.inci.length+' bileşen)', '<div class="inci">'+esc(D.inci.join(', '))+'</div>');
      if(D.url) g += bol('Kaynak', '<p><a href="'+esc(D.url)+'" target="_blank" rel="noopener">'+esc(D.kaynak)+' ürün sayfası</a></p>');
      if(D.feragat) g += '<p class="feragat">'+esc(D.feragat)+'</p>';
    }
    var gv = document.getElementById('cekGovde');
    gv.innerHTML = '';
    gv.appendChild(fotoKutu(u));
    var kalan = document.createElement('div');
    kalan.innerHTML = g;
    gv.appendChild(kalan);
    perde.hidden = false;
    document.getElementById('cekKapat').focus();
  }
  function kapat(){ perde.hidden = true; if(sonOdak && sonOdak.focus) sonOdak.focus(); }
  document.getElementById('cekKapat').addEventListener('click', kapat);
  perde.addEventListener('click', function(e){ if(e.target===perde) kapat(); });
  document.addEventListener('keydown', function(e){ if(e.key==='Escape' && !perde.hidden) kapat(); });

  /* ---- kopyalar ---- */"""
assert '  /* ---- kopyalar ---- */' in h
h = h.replace('  /* ---- kopyalar ---- */', JS)

h = h.replace("""         fotoğraflar. Aday kartlarını onaylayıp reddedebilir, seçimlerini
         Firestore'a yazmak üzere dışa alabilirsin.""",
"""         fotoğraflar. Karta tıkla — ne için, nasıl kullanılır, içindekiler ve
         içerikten üretilmiş uyarılar açılır. Adayları onaylayıp reddedebilir,
         seçimlerini dışa alabilirsin.""")

io.open(t, 'w', encoding='utf-8').write(h)
print('cekmece eklendi')
