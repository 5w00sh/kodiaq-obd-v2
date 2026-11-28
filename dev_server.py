"""Local development server for the V2 PWA."""
import argparse
import ipaddress
import ssl
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
SCOPE = "/kodiaq-obd-v2/"
ASSETS = {
    "index.html": "text/html; charset=utf-8",
    "manifest.json": "application/manifest+json",
    "sw.js": "text/javascript",
    "icon.svg": "image/svg+xml",
    "vendor/leaflet.js": "text/javascript",
    "vendor/leaflet.css": "text/css",
    "vendor/LICENSE-leaflet.txt": "text/plain",
}


class AppHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.serve(send_body=True)

    def do_HEAD(self):
        self.serve(send_body=False)

    def serve(self, send_body):
        path = urlsplit(self.path).path
        if path in ("/", SCOPE.rstrip("/")):
            self.send_response(302)
            self.send_header("Location", SCOPE)
            self.end_headers()
            return
        name = path[len(SCOPE):] or "index.html"
        if not path.startswith(SCOPE) or name not in ASSETS:
            self.send_error(404)
            return
        data = (ROOT / name).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ASSETS[name])
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        if send_body:
            self.wfile.write(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bind", default="127.0.0.1", type=ipaddress.IPv4Address)
    parser.add_argument("--port", type=int, default=8422)
    parser.add_argument("--cert", type=Path)
    parser.add_argument("--key", type=Path)
    args = parser.parse_args()
    if bool(args.cert) != bool(args.key):
        parser.error("--cert and --key must be supplied together")
    lan = any(args.bind in ipaddress.ip_network(net) for net in
              ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))
    if not args.bind.is_loopback and not (lan and args.cert):
        parser.error("use loopback or a specific private LAN address with HTTPS")
    with ThreadingHTTPServer((str(args.bind), args.port), AppHandler) as server:
        scheme = "http"
        if args.cert:
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.load_cert_chain(args.cert, args.key)
            server.socket = context.wrap_socket(server.socket, server_side=True)
            scheme = "https"
        print(f"{scheme}://{args.bind}:{server.server_port}{SCOPE}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
