# -*- coding: utf-8 -*-
"""Tarayici ile disk arasinda kopru.

  GET  /kuyruk        -> [[id, sorgu], ...]  henuz gorseli bulunmamis urunler
  POST /sonuc         -> govde: "id https://...\n..."  -> gorsel_bulgu.txt
  GET  /durum         -> {kalan, yazilan}

CORS acik; sadece 127.0.0.1'e baglanir.
"""
import json, io, os, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SORGU = os.path.join(KOK, 'analiz', 'kuyruk_ascii.json')
TAM = os.path.join(KOK, 'analiz', 'sorgular.json')
BULGU = os.path.join(KOK, 'analiz', 'gorsel_bulgu.txt')


def tam_idler():
    return [x[0] for x in json.load(open(TAM, encoding='utf-8'))]


def yazilanlar():
    s = set()
    if os.path.exists(BULGU):
        for l in io.open(BULGU, encoding='utf-8'):
            p = l.split()
            if p:
                s.add(p[0])
    return s


def kuyruk():
    idler = tam_idler()
    yaz = yazilanlar()
    onek = {i[:8]: i for i in idler}
    out = []
    for kisa, q in json.load(open(SORGU, encoding='utf-8')):
        t = onek.get(kisa)
        if t and t not in yaz:
            out.append([kisa, q])
    return out


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Access-Control-Allow-Private-Network', 'true')

    def _gonder(self, obj, tur='application/json'):
        govde = (json.dumps(obj, ensure_ascii=False) if tur.endswith('json')
                 else str(obj)).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', tur + '; charset=utf-8')
        self.send_header('Content-Length', str(len(govde)))
        self._cors()
        self.end_headers()
        self.wfile.write(govde)

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        if self.path.startswith('/kuyruk'):
            self._gonder(kuyruk())
        elif self.path.startswith('/durum'):
            self._gonder({'kalan': len(kuyruk()), 'yazilan': len(yazilanlar())})
        else:
            self._gonder({'ok': True})

    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0)
        ham = self.rfile.read(n).decode('utf-8', 'replace')
        idler = tam_idler()
        onek = {i[:8]: i for i in idler}
        yaz = yazilanlar()
        ek = []
        for satir in ham.splitlines():
            p = satir.split()
            if len(p) < 2 or not p[1].startswith('http'):
                continue
            t = onek.get(p[0])
            if not t or t in yaz:
                continue
            yaz.add(t)
            ek.append('%s %s' % (t, p[1]))
        if ek:
            with io.open(BULGU, 'a', encoding='utf-8') as f:
                f.write('\n'.join(ek) + '\n')
        self._gonder({'eklendi': len(ek)})


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print('kopru: http://127.0.0.1:%d  kuyruk %d' % (port, len(kuyruk())))
    sys.stdout.flush()
    ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()
