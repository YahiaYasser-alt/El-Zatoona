"""
El Zatoona — Local Web Server, PDF Extractor & Kaggle API Proxy

Serves the frontend in ./web on http://localhost:3000 with no-store cache headers,
extracts text from uploaded PDFs via pypdf (when installed), and proxies /api/proxy
requests to the Kaggle FastAPI + ngrok backend to eliminate CORS or ngrok warning issues.
"""

import base64
import io
import json
import mimetypes
import socket
import urllib.error
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WEB_DIR = (ROOT / "web").resolve()
SAMPLE_DOC = ROOT / "data" / "sample_embedded_project.md"
COURSE_DOCS_DIR = ROOT / "data" / "course_projects"
PORT = 3000


class ElZatoonaHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def log_message(self, format, *args):
        print(f"[El Zatoona] {args[0]}")

    def end_headers(self):
        # Always serve fresh frontend assets during local dev / demos
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        super().end_headers()

    def _send_json(self, status: int, data: dict):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        if length > 25 * 1024 * 1024:
            raise ValueError("Request body too large (max 25 MB)")
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8") or "{}")

    def do_GET(self):
        clean_path = self.path.split("?", 1)[0]

        if clean_path == "/api/course_files":
            files = []
            if COURSE_DOCS_DIR.is_dir():
                for p in sorted(COURSE_DOCS_DIR.glob("*.md")):
                    files.append({
                        "filename": p.name,
                        "content": p.read_text(encoding="utf-8"),
                    })
            self._send_json(200, {"files": files})
            return

        if clean_path == "/api/sample":
            if SAMPLE_DOC.exists():
                content = SAMPLE_DOC.read_text(encoding="utf-8")
                self._send_json(
                    200,
                    {
                        "filename": "CSE411s_Home_Appliances_Control.md",
                        "content": content,
                    },
                )
            else:
                self._send_json(404, {"error": "Sample document not found"})
            return

        if clean_path == "/":
            self.path = "/index.html"
            return super().do_GET()

        # Strict path traversal guard
        candidate = (WEB_DIR / clean_path.lstrip("/")).resolve()
        try:
            candidate.relative_to(WEB_DIR)
        except ValueError:
            self._send_json(403, {"error": "Forbidden"})
            return

        if not candidate.exists() or not candidate.is_file():
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        clean_path = self.path.split("?", 1)[0]

        if clean_path == "/api/extract_pdf":
            try:
                req = self._read_json()
                b64 = req.get("data_base64", "")
                if not b64:
                    self._send_json(400, {"error": "Missing PDF payload"})
                    return
                raw = base64.b64decode(b64)
                from pypdf import PdfReader

                reader = PdfReader(io.BytesIO(raw))
                pages = [p.extract_text() or "" for p in reader.pages]
                text = "\n\n".join(pages).strip()
                if not text:
                    self._send_json(422, {"error": "No selectable text found in PDF (it may be scanned images)."})
                    return
                self._send_json(200, {"content": text, "pages": len(reader.pages)})
            except ImportError:
                self._send_json(501, {"error": "pypdf is not installed locally. Run: pip install pypdf"})
            except Exception as e:
                self._send_json(400, {"error": f"Failed to read PDF: {e}"})
            return

        if clean_path == "/api/proxy":
            try:
                req = self._read_json()
                base_url = str(req.get("base_url", "")).strip().rstrip("/")
                endpoint = str(req.get("endpoint", "")).strip()
                method = str(req.get("method", "POST")).upper()
                api_key = str(req.get("api_key", "")).strip()
                payload = req.get("payload")

                if not base_url.startswith(("http://", "https://")):
                    self._send_json(400, {"error": "Backend URL must start with http:// or https://"})
                    return
                if not endpoint.startswith("/"):
                    endpoint = "/" + endpoint
                if method not in ("GET", "POST", "PUT", "PATCH", "DELETE"):
                    self._send_json(400, {"error": f"Unsupported HTTP method: {method}"})
                    return

                target = base_url + endpoint
                headers = {
                    "ngrok-skip-browser-warning": "true",
                    "Accept": "application/json",
                }
                if api_key:
                    headers["Authorization"] = f"Bearer {api_key}"

                data_bytes = None
                if method in ("POST", "PUT", "PATCH"):
                    headers["Content-Type"] = "application/json"
                    data_bytes = json.dumps(payload or {}).encode("utf-8")

                upstream = urllib.request.Request(target, data=data_bytes, headers=headers, method=method)
                with urllib.request.urlopen(upstream, timeout=150) as resp:
                    raw = resp.read().decode("utf-8", errors="ignore")
                    try:
                        parsed = json.loads(raw)
                    except Exception:
                        parsed = {"error": "Backend returned non-JSON response (is ngrok running?)", "raw": raw[:300]}
                    self._send_json(resp.status, parsed)
            except urllib.error.HTTPError as e:
                err_body = e.read().decode("utf-8", errors="ignore")
                try:
                    parsed = json.loads(err_body)
                except Exception:
                    parsed = {"error": err_body[:400] or str(e)}
                self._send_json(e.code, parsed)
            except (urllib.error.URLError, socket.timeout, TimeoutError) as e:
                self._send_json(504, {"error": f"Backend unreachable or timed out: {e}"})
            except Exception as e:
                self._send_json(502, {"error": f"Proxy error: {e}"})
            return

        self._send_json(404, {"error": "Not found"})


def main():
    mimetypes.add_type("application/javascript", ".js")
    mimetypes.add_type("text/css", ".css")
    server = ThreadingHTTPServer(("127.0.0.1", PORT), ElZatoonaHandler)
    print(f"El Zatoona is running at http://localhost:{PORT}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
        server.server_close()


if __name__ == "__main__":
    main()
