import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .assets import get_asset, load_assets
from .response import Response
from .service import Service
from .validation import Rejection


class Handler(BaseHTTPRequestHandler):
    timeout = 20

    def log_message(self, *args):
        pass

    def send_payload(self, result):
        self.send_response(result.status)
        self.send_header("Content-Type", result.mime)
        self.send_header("Content-Length", str(len(result.data)))
        self.send_header("Cache-Control", "no-store")
        for key, value in result.headers.items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(result.data)
        self.wfile.flush()

    def parse_body(self):
        if self.headers.get_content_type() != "application/json":
            raise Rejection("请使用 JSON 请求", 415)
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise Rejection("请求长度有误", 400)
        if not 0 < length <= 16384:
            raise Rejection("请求长度应在 1 到 16384 字节内", 413)
        try:
            body = json.loads(self.rfile.read(length))
        except (ValueError, RecursionError):
            raise Rejection("无法识别请求内容", 400)
        if not isinstance(body, dict):
            raise Rejection("参数须为对象", 400)
        return body

    def do_GET(self):
        try:
            self.send_payload(
                get_asset(self.server.assets, self.path.partition("?")[0])
            )
        except Rejection as e:
            self.send_payload(Response.json(dict(error=str(e)), e.status))

    def do_POST(self):
        sent = False
        try:
            if not self.path.startswith("/loom/"):
                raise Rejection("未知路径", 404)
            with self.server.service.handle(self.path[6:], self.parse_body()) as result:
                sent = True
                self.send_payload(result)
        except Rejection as e:
            self.send_payload(Response.json(dict(error=str(e)), e.status))
        except OSError:
            if not sent:
                self.send_payload(Response.json(dict(error="介质或连接不可用"), 503))


class Server(ThreadingHTTPServer):
    daemon_threads = False
    request_queue_size = 64

    def __init__(self, address):
        self.assets = load_assets()
        self.service = Service()
        try:
            super().__init__(address, Handler)
        except BaseException:
            self.service.close()
            raise

    def server_close(self):
        super().server_close()
        self.service.close()
