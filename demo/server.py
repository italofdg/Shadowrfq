from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from engine import ShadowRFQEngine, RFQError

engine = ShadowRFQEngine()

class Handler(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        body = json.dumps(payload, indent=2).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/rfq/"):
            rfq_id = self.path.rsplit("/", 1)[-1]
            try:
                self._send(200, engine.public_state(rfq_id))
            except RFQError as e:
                self._send(404, {"error": str(e)})
            return
        self._send(200, {"service": "ShadowRFQ reference TEE engine", "status": "ok"})

    def do_POST(self):
        try:
            size = int(self.headers.get("content-length", "0"))
            data = json.loads(self.rfile.read(size) or b"{}")
            if self.path == "/rfq":
                result = engine.create_rfq(**data)
            elif self.path == "/quote":
                result = engine.submit_quote(**data)
            elif self.path == "/close":
                result = engine.close_rfq(**data)
            else:
                self._send(404, {"error": "not found"}); return
            self._send(200, result)
        except (RFQError, TypeError, ValueError, json.JSONDecodeError) as e:
            self._send(400, {"error": str(e)})

if __name__ == "__main__":
    print("ShadowRFQ demo listening on http://127.0.0.1:8080")
    ThreadingHTTPServer(("127.0.0.1", 8080), Handler).serve_forever()
