"""Local dashboard. Run python app.py and open http://127.0.0.1:8765."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
from promptfence import analyze

PAGE = Path(__file__).with_name('index.html')
class Handler(BaseHTTPRequestHandler):
    def send(self, status, content, mime):
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(content)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(content)
    def do_GET(self):
        if self.path != '/':
            self.send(404, b'Not found', 'text/plain'); return
        self.send(200, PAGE.read_bytes(), 'text/html; charset=utf-8')
    def do_POST(self):
        if self.path != '/analyze':
            self.send(404, b'Not found', 'text/plain'); return
        try:
            size = int(self.headers.get('Content-Length', '0'))
            if size < 1 or size > 600_000: raise ValueError('Invalid input size')
            data = json.loads(self.rfile.read(size))
            text = data.get('text') if isinstance(data, dict) else None
            if not isinstance(text, str) or len(text) > 100_000: raise ValueError('Text must be at most 100,000 characters')
            result = analyze(text)
            self.send(200, json.dumps(result).encode(), 'application/json')
        except (ValueError, UnicodeError, TypeError):
            self.send(400, b'{"error":"Invalid input"}', 'application/json')
    def log_message(self, *args): pass

if __name__ == '__main__':
    print('PromptFence: http://127.0.0.1:8765 (Ctrl+C to stop)')
    with ThreadingHTTPServer(('127.0.0.1', 8765), Handler) as server:
        try: server.serve_forever()
        except KeyboardInterrupt: pass
