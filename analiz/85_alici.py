# -*- coding: utf-8 -*-
"""Tarayıcıdan (Trendyol arama sonuçları, Gemini çıktıları) yerel diske veri alan küçük sunucu (27.10.2026).

    python analiz/85_alici.py            # 127.0.0.1:8765, analiz/guncel/gece/ altına yazar
POST /kaydet?ad=<dosya adı>  gövde = ham bayt (JSON ya da görsel). Yalnız 127.0.0.1'i dinler; ad'da klasör ayırıcı kabul edilmez.
"""
import os, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'guncel', 'gece')
os.makedirs(KOK, exist_ok=True)


class A(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Access-Control-Allow-Private-Network', 'true')

    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()

    def do_POST(self):
        ad = parse_qs(urlparse(self.path).query).get('ad', [''])[0]
        if not re.fullmatch(r'[\w.\-]{1,120}', ad):
            self.send_response(400); self._cors(); self.end_headers(); return
        n = int(self.headers.get('Content-Length', 0))
        open(os.path.join(KOK, ad), 'wb').write(self.rfile.read(n))
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(b'ok')

    def do_GET(self):                       # GET /<ad>: gece/ altındaki dosyayı verir (iş listesi)
        ad = urlparse(self.path).path.lstrip('/')
        f = os.path.join(KOK, ad)
        if not re.fullmatch(r'[\w.\-]{1,120}', ad) or not os.path.isfile(f):
            self.send_response(404); self._cors(); self.end_headers(); return
        self.send_response(200); self._cors(); self.end_headers(); self.wfile.write(open(f, 'rb').read())

    def log_message(self, *a):
        pass


ThreadingHTTPServer(('127.0.0.1', 8765), A).serve_forever()
