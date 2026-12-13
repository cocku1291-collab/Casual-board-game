"""Server LAN Meja Kartu. Jalankan: python server.py  (hanya butuh Python 3)."""
import json, os, socket, sys, threading, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import unquote

DIR = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get('PORT') or (sys.argv[1] if len(sys.argv) > 1 else 8000))
L = threading.Lock()
MIME = {'.svg': 'image/svg+xml', '.js': 'text/javascript; charset=utf-8', '.wav': 'audio/wav', '.mp3': 'audio/mpeg',
        '.ogg': 'audio/ogg', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.css': 'text/css; charset=utf-8'}
S = {'host': False, 'names': [], 'inbox': [], 'views': {}, 'seen': 0, 'hp': True}


def expire():
    """Bubarkan room jika host tidak terdengar lagi (tab ditutup / koneksi putus)."""
    if S['host'] and time.time() - S['seen'] > 120:
        S.update(host=False, names=[], inbox=[], views={})


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('10.255.255.255', 1))
        return s.getsockname()[0]
    except Exception:
        return '127.0.0.1'
    finally:
        s.close()


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def out(self, obj, code=200, ctype='application/json'):
        b = obj if isinstance(obj, bytes) else json.dumps(obj).encode()
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(b)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        p = self.path.split('?')[0]
        if p in ('/', '/index.html'):
            with open(os.path.join(DIR, 'index.html'), 'rb') as f:
                return self.out(f.read(), ctype='text/html; charset=utf-8')
        if p.startswith('/assets/'):
            base = os.path.join(DIR, 'assets')
            fp = os.path.normpath(os.path.join(DIR, unquote(p).lstrip('/').replace('/', os.sep)))
            if fp.startswith(base + os.sep) and os.path.isfile(fp):
                with open(fp, 'rb') as f:
                    return self.out(f.read(), ctype=MIME.get(os.path.splitext(fp)[1].lower(), 'application/octet-stream'))
            return self.out({}, 404)
        with L:
            expire()
            if p == '/api/lobby':
                return self.out({'host': S['host'], 'names': S['names']})
            if p == '/api/inbox':
                S['seen'] = time.time()
                r, S['inbox'] = S['inbox'], []
                return self.out(r)
            if p == '/api/view':
                pid = self.path.split('pid=')[1].split('&')[0] if 'pid=' in self.path else ''
                return self.out({'html': S['views'].get(pid, ''), 'names': S['names'], 'hp': S['hp']})
        self.out({}, 404)

    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0)
        try:
            b = json.loads(self.rfile.read(n) or b'{}')
        except ValueError:
            b = {}
        p = self.path
        with L:
            expire()
            if p == '/api/host':
                nme = (b.get('name') or '').strip()[:13] or 'Pemain 1'
                S.update(host=True, names=[nme], inbox=[], views={}, seen=time.time(), hp=True)
                return self.out({'pid': 0, 'name': nme})
            if p == '/api/join':
                if not S['host']:
                    return self.out({'err': 'Belum ada host. Minta teman membuat room dulu.'}, 400)
                # host yang tidak ikut bermain tidak dihitung sebagai pemain
                if len([n for n in S['names'] if n]) - (0 if S['hp'] else 1) >= 6:
                    return self.out({'err': 'Room penuh (maksimal 6 pemain).'}, 400)
                nme = (b.get('name') or '').strip()[:13] or 'Pemain %d' % (len(S['names']) + 1)
                S['names'].append(nme)
                return self.out({'pid': len(S['names']) - 1, 'name': nme})
            if p == '/api/hostplay':
                S['hp'] = bool(b.get('play'))
                return self.out({})
            if p == '/api/leave':
                try:
                    pid = int(b.get('pid'))
                except (TypeError, ValueError):
                    pid = -1
                if 0 < pid < len(S['names']):
                    S['names'][pid] = ''
                    S['views'].pop(str(pid), None)
                return self.out({})
            if p == '/api/close':
                S.update(host=False, names=[], inbox=[], views={})
                return self.out({})
            if p == '/api/act':
                S['inbox'].append(b)
                return self.out({})
            if p == '/api/views':
                S['views'] = {str(k): v for k, v in b.items()}
                return self.out({})
        self.out({}, 404)


if __name__ == '__main__':
    ip = lan_ip()
    print('Meja Kartu siap.')
    print('  Host buka   : http://localhost:%d' % PORT)
    print('  Pemain lain : http://%s:%d  (satu WiFi/jaringan yang sama)' % (ip, PORT))
    print('Tekan Ctrl+C untuk berhenti.')
    ThreadingHTTPServer(('0.0.0.0', PORT), H).serve_forever()
