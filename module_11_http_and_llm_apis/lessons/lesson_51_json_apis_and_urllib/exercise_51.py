# Lesson 51 Exercise: JSON APIs with urllib.request
# Complete each # TODO function using only Python stdlib (zero internet calls).
# Run this file until every check at the bottom prints [PASS]!

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import threading
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


# --- Task 1: Encode a dict payload as UTF-8 JSON bytes ---
def encode_json_body(payload: dict[str, object]) -> bytes:
    """Serialize payload to JSON and encode it as UTF-8 bytes."""
    # TODO: Return json.dumps(payload).encode("utf-8")
    return b""


# --- Task 2: Build a POST Request with Content-Type and UTF-8 JSON body ---
def make_json_post_request(url: str, payload: dict[str, object], token: str | None = None) -> Request:
    """Return a urllib.request.Request configured for a JSON POST."""
    # TODO: Set Content-Type: application/json, add Authorization: Bearer <token>
    # if token is provided, encode payload with encode_json_body, and return Request(..., method="POST").
    return Request(url)


# --- Task 3: Execute a JSON request and handle HTTPError before URLError ---
def fetch_json_safe(req: Request, timeout_s: float = 3.0) -> dict[str, object]:
    """Send req with urlopen(timeout=timeout_s). Return {ok, status, data|error}."""
    # TODO:
    # - On 2xx: return {"ok": True, "status": resp.status, "data": json.loads(resp.read().decode("utf-8"))}
    # - On HTTPError: read exc.read().decode("utf-8"), parse JSON if possible,
    #   and return {"ok": False, "status": exc.code, "error": parsed_or_raw}
    # - On URLError: return {"ok": False, "status": None, "error": str(exc.reason)}
    return {"ok": False, "status": -1, "error": "not implemented"}


# --- Local mock server for offline checks (do not edit below) ---
class _CheckHandler(BaseHTTPRequestHandler):
    def _reply(self, code: int, body: dict[str, object]) -> None:
        raw = json.dumps(body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        data = json.loads(self.rfile.read(length).decode("utf-8"))
        if self.path == "/echo":
            self._reply(
                200,
                {
                    "echo": data,
                    "auth": self.headers.get("Authorization"),
                },
            )
        elif self.path == "/fail":
            self._reply(400, {"error": "bad prompt"})
        else:
            self._reply(404, {"error": "not found"})

    def log_message(self, format: str, *args: object) -> None:
        pass


# ================= CHECKS (do not edit below) =================
print("=== Lesson 51 Exercise Checks ===")

encoded = encode_json_body({"prompt": "hello"})
if not encoded:
    print("[TODO] Task 1: encode_json_body returned empty bytes.")
elif isinstance(encoded, bytes) and json.loads(encoded.decode("utf-8")) == {"prompt": "hello"}:
    print("[PASS] Task 1: encode_json_body serialized dict to UTF-8 JSON bytes.")
else:
    print(f"[FAIL] Task 1: got {encoded!r}.")

server = HTTPServer(("127.0.0.1", 0), _CheckHandler)
port = server.server_address[1]
thread = threading.Thread(target=server.serve_forever, daemon=True)
thread.start()
base_url = f"http://127.0.0.1:{port}"

try:
    req = make_json_post_request(f"{base_url}/echo", {"msg": "hi"}, token="tok-abc")
    if req.get_method() != "POST" or req.data is None:
        print("[TODO] Task 2: make_json_post_request did not build a POST request with data.")
    elif req.get_header("Content-type") == "application/json" and req.get_header("Authorization") == "Bearer tok-abc":
        print("[PASS] Task 2: make_json_post_request set POST, headers, and UTF-8 JSON body.")
    else:
        print(f"[FAIL] Task 2: headers={dict(req.header_items())!r}.")

    ok_res = fetch_json_safe(req)
    bad_req = make_json_post_request(f"{base_url}/fail", {"msg": "bad"})
    err_res = fetch_json_safe(bad_req)
    if ok_res.get("status") == -1:
        print("[TODO] Task 3: fetch_json_safe is not implemented yet.")
    elif (
        ok_res == {
            "ok": True,
            "status": 200,
            "data": {"echo": {"msg": "hi"}, "auth": "Bearer tok-abc"},
        }
        and err_res == {"ok": False, "status": 400, "error": {"error": "bad prompt"}}
    ):
        print("[PASS] Task 3: fetch_json_safe handled 200 OK and 400 HTTPError cleanly.")
    else:
        print(f"[FAIL] Task 3: ok_res={ok_res!r}, err_res={err_res!r}.")
finally:
    server.shutdown()
    server.server_close()
    thread.join(timeout=2.0)

closed_res = fetch_json_safe(Request(f"{base_url}/echo", method="GET"), timeout_s=1.0)
if closed_res.get("status") is None and closed_res.get("ok") is False:
    print("[PASS] Task 3 (URLError): fetch_json_safe caught connection error after shutdown.")
elif closed_res.get("status") != -1:
    print(f"[FAIL] Task 3 (URLError): got {closed_res!r}.")
