from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit
import json

ORDERS = [{"order_id": f"P{i:03d}", "amount": i * 10,
           "updated_at": "2026-01-01T12:00:00Z", "status": "paid"}
          for i in range(1, 7)]

class API(BaseHTTPRequestHandler):
    def do_GET(self):
        request = urlsplit(self.path)
        if request.path != "/orders":
            self.send_error(404)
            return
        try:
            page = int(parse_qs(request.query).get("page", ["1"])[0])
            if page < 1:
                raise ValueError("page")
        except ValueError:
            self.send_error(400)
            return
        start = (page - 1) * 2
        body = json.dumps({"items": ORDERS[start:start + 2],
                           "next_page": page + 1 if start + 2 < len(ORDERS) else None,
                           "total": len(ORDERS)}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    print("Mock local na porta 8090; encerre com Ctrl+C")
    ThreadingHTTPServer(("0.0.0.0", 8090), API).serve_forever()
