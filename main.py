import gzip
import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler
from http.server import ThreadingHTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def load_assets() -> dict[str, tuple[bytes, bytes | None, str, str]]:
    html_raw = (BASE_DIR / 'index.html').read_bytes()
    html_gz = gzip.compress(html_raw, compresslevel=6)
    assets: dict[str, tuple[bytes, bytes | None, str, str]] = {
        '/': (html_raw, html_gz, 'text/html; charset=utf-8', 'no-cache'),
        '/index.html': (html_raw, html_gz, 'text/html; charset=utf-8', 'no-cache'),
    }
    icon_path = BASE_DIR / 'images' / 'icon.jpg'
    if icon_path.is_file():
        icon_raw = icon_path.read_bytes()
        assets['/images/icon.jpg'] = (
            icon_raw,
            None,
            'image/jpeg',
            'public, max-age=86400',
        )
    return assets


ASSETS = load_assets()


class BlogHandler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def do_GET(self) -> None:
        path = self.path.split('?', 1)[0]
        asset = ASSETS.get(path)
        if asset is None:
            self.send_response(HTTPStatus.NOT_FOUND)
            self.send_header('Content-Length', '0')
            self.end_headers()
            return

        raw_body, gz_body, content_type, cache_control = asset
        accepts_gzip = 'gzip' in self.headers.get('Accept-Encoding', '')
        use_gzip = gz_body is not None and accepts_gzip
        body = gz_body if use_gzip and gz_body is not None else raw_body

        self.send_response(HTTPStatus.OK)
        self.send_header('Content-Type', content_type)
        self.send_header('Cache-Control', cache_control)
        if use_gzip:
            self.send_header('Content-Encoding', 'gzip')
            self.send_header('Vary', 'Accept-Encoding')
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
