# -*- coding: utf-8 -*-
"""Google AI Modu sorgulari icin yerel yardimci sunucu (yalniz 127.0.0.1).

    python analiz/68_ai_sunucu.py        -> http://127.0.0.1:8765
GET  /sorgular.json        analiz/guncel/ai_mod/sorgular.json
POST /kaydet?i=<n>         govdeyi analiz/guncel/ai_mod/cevap_<n>.txt olarak yazar
Tarayicidaki sayfa (google.com) buraya fetch ile eristigi icin CORS ve Private-Network basliklari eklenir.
"""
import http.server, os, urllib.parse

KOK = os.path.join('analiz', 'guncel', 'ai_mod')


class H(http.server.BaseHTTPRequestHandler):
    def _bas(self, kod=200, tur='text/plain; charset=utf-8'):
        self.send_response(kod)
        self.send_header('Content-Type', tur)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Access-Control-Allow-Private-Network', 'true')
        self.end_headers()

    def do_OPTIONS(self):
        self._bas(204)

    def do_GET(self):
        if self.path.startswith('/sorgular.json'):
            self._bas(200, 'application/json; charset=utf-8')
            self.wfile.write(open(os.path.join(KOK, 'sorgular.json'), 'rb').read())
        else:
            self._bas(404)

    def do_POST(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        i = int(q['i'][0])
        n = int(self.headers.get('Content-Length', 0))
        open(os.path.join(KOK, 'cevap_%02d.txt' % i), 'wb').write(self.rfile.read(n))
        self._bas(200)
        self.wfile.write(b'ok')

    def log_message(self, *a):
        pass


http.server.ThreadingHTTPServer(('127.0.0.1', 8765), H).serve_forever()
