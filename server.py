import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / 'data' / 'content.json'
DEFAULT_CONTENT = {
    'storyTitle': "From a small pushcart to a La Paz icon",
    'storyParagraphs': [
        "Bar-oy is simply meatballs dipped in a homemade sauce which, in 1920, gave Domingo Lorada, then 21 years old, the idea of combining it into a tasty dish. Thereafter, Inggo’s Batchoy was sold along the sidewalk of Luna Street in La Paz.",
        "Lorada continued selling his batchoy during World War II and later moved to the La Paz Market, where he improved its quality and taste. There is no doubt that La Paz became famous because of batchoy, now known not only locally but all over the Philippines.",
        "Helpers eventually started putting up their own batchoy businesses, and others followed suit. However, Inggo’s Batchoy remains a well-visited stall inside the La Paz Market. Two of his five children continued to preserve the memory of Tatay Inggo: Adelaida L. Prado and Virgilia L. Guillergan (Mujeres Notes Special Issue, December 2, 1954).",
        "In 1984, the Iloilo Chamber of Commerce and Industry and the Real Estate Builders and Subdivision Owners Association awarded a trophy to Domingo Lorada as an Outstanding Pioneer in Batchoy Food Products.",
        "Presently, Inggo’s Original La Paz Batchoy Since 1920 is located at Magsaysay Village, La Paz, Iloilo City (at the back of Iloilo Sports Complex), under the management of Raul L. Guillergan, the first grandson of Domingo and son of Virgilia, his youngest child.",
        "Inggo’s serves three varieties of batchoy: miki, miswa, and bihon, best paired with puto or bread."
    ],
    'menuItems': [
        {
            'tag': 'Signature',
            'title': 'Pork Batchoy',
            'description': 'Meko/Miswa/Biho/Sotanghon',
            'price': 'Special ₱80 | Super ₱100 | Extra ₱120 | Grande ₱140'
        },
        {
            'tag': 'Premium',
            'title': 'Beef Batchoy',
            'description': 'Meko/Miswa/Biho/Sotanghon',
            'price': 'Special ₱100 | Super ₱120 | Extra ₱140 | Grande ₱150'
        },
        {
            'tag': 'Add-Ons',
            'title': 'Extra Toppings',
            'description': 'Fresh Egg ₱15 | Extra Garlic ₱15 | Extra Chicharon ₱15 | Puto ₱20 | Pandesai ₱15',
            'price': ''
        }
    ]
}


def load_content():
    if DATA_FILE.exists():
        try:
            with DATA_FILE.open('r', encoding='utf-8') as handle:
                return json.load(handle)
        except Exception:
            return DEFAULT_CONTENT.copy()
    return DEFAULT_CONTENT.copy()


def save_content(content):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with DATA_FILE.open('w', encoding='utf-8') as handle:
        json.dump(content, handle, indent=2)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == '/api/content':
            self._send_json(200, load_content())
            return

        if path == '/api/health':
            self._send_json(200, {'status': 'ok'})
            return

        if path in ('/admin', '/admin.html'):
            self._serve_file('admin.html')
            return

        if path in ('/', '/index.html'):
            self._serve_file('index.html')
            return

        self._serve_file(path.lstrip('/'))

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == '/api/content':
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length).decode('utf-8') if length else '{}'
            try:
                incoming = json.loads(body) if body else {}
            except json.JSONDecodeError:
                self._send_json(400, {'success': False, 'message': 'Invalid JSON payload'})
                return

            current = load_content()
            updated = {
                **current,
                **incoming,
                'menuItems': incoming.get('menuItems', current.get('menuItems', [])),
                'storyParagraphs': incoming.get('storyParagraphs', current.get('storyParagraphs', []))
            }
            save_content(updated)
            self._send_json(200, {'success': True, 'content': updated})
            return

        self._send_json(404, {'success': False, 'message': 'Not found'})

    def _serve_file(self, relative_path):
        if relative_path == '':
            relative_path = 'index.html'

        safe_path = (ROOT / relative_path).resolve()
        if not str(safe_path).startswith(str(ROOT)):
            self._send_text(403, 'Forbidden')
            return

        if not safe_path.exists() or not safe_path.is_file():
            self._send_text(404, 'Not found')
            return

        content_type = self._content_type(relative_path)
        data = safe_path.read_bytes()
        self.send_response(200)
        self.send_header('Content-Type', content_type)
        self.end_headers()
        self.wfile.write(data)

    def _send_json(self, status_code, payload):
        body = json.dumps(payload).encode('utf-8')
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_text(self, status_code, text):
        body = text.encode('utf-8')
        self.send_response(status_code)
        self.send_header('Content-Type', 'text/plain; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _content_type(self, relative_path):
        ext = Path(relative_path).suffix.lower()
        if ext == '.html':
            return 'text/html; charset=utf-8'
        if ext == '.css':
            return 'text/css; charset=utf-8'
        if ext == '.js':
            return 'application/javascript; charset=utf-8'
        if ext == '.json':
            return 'application/json; charset=utf-8'
        if ext in {'.jpg', '.jpeg'}:
            return 'image/jpeg'
        if ext == '.png':
            return 'image/png'
        if ext == '.svg':
            return 'image/svg+xml'
        return 'application/octet-stream'


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 3000))
    server = ThreadingHTTPServer(('0.0.0.0', port), Handler)
    print(f'Backend running at http://localhost:{port}')
    server.serve_forever()
