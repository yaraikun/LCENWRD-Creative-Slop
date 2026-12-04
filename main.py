import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler
from http.server import ThreadingHTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ROUTES = {
    '/': (BASE_DIR / 'index.html', 'text/html; charset=utf-8'),
    '/index.html': (BASE_DIR / 'index.html', 'text/html; charset=utf-8'),
    '/images/icon.jpg': (BASE_DIR / 'images' / 'icon.jpg', 'image/jpeg'),
}


class BlogHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        path = self.path.split('?', 1)[0]
        route = ROUTES.get(path)
        if route is None or not route[0].is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        file_path, content_type = route
        body = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        return


def main() -> None:
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', '8080'))
    server = ThreadingHTTPServer((host, port), BlogHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
