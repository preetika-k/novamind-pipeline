"""Simple HTTP server for the NovaMind dashboard preview (no third-party deps)."""

import http.server
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlparse

# Add project to path and load .env
PROJECT_DIR = Path(__file__).parent
sys.path.insert(0, str(PROJECT_DIR))
os.chdir(PROJECT_DIR)

# Load .env manually (no third-party dep needed)
env_file = PROJECT_DIR / ".env"
if env_file.exists():
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, _, val = line.partition("=")
            os.environ.setdefault(key.strip(), val.strip())

STATIC_DIR = Path(__file__).parent / "static"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/" or path == "":
            self._serve_file(STATIC_DIR / "dashboard.html", "text/html")
        elif path.startswith("/api/"):
            self._handle_api_get(path)
        else:
            file_path = STATIC_DIR / path.lstrip("/")
            if file_path.exists():
                ct = "text/html" if path.endswith(".html") else "application/octet-stream"
                self._serve_file(file_path, ct)
            else:
                self._json_response(404, {"error": "Not found"})

    def do_POST(self):
        path = urlparse(self.path).path
        content_len = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_len) if content_len else b""
        self._handle_api_post(path, body)

    def _handle_api_get(self, path):
        import db
        db.init_db()

        if path == "/api/campaigns":
            self._json_response(200, db.list_campaigns())
        elif path.startswith("/api/campaigns/"):
            cid = int(path.split("/")[-1])
            from analytics import get_campaign_report
            report = get_campaign_report(cid)
            if report:
                self._json_response(200, report)
            else:
                self._json_response(404, {"error": "Not found"})
        elif path.startswith("/api/variants/"):
            cid = int(path.split("/")[-1])
            self._json_response(200, db.get_variants(cid))
        elif path == "/api/contacts":
            self._json_response(200, db.list_contacts())
        elif path == "/api/analytics":
            self._json_response(200, db.get_all_analytics())
        else:
            self._json_response(404, {"error": "Not found"})

    def _handle_api_post(self, path, body):
        import db
        db.init_db()
        db.seed_contacts()

        if path == "/api/pipeline/run":
            import asyncio
            from pipeline import run_pipeline
            data = json.loads(body) if body else {}
            topic = data.get("topic", "")
            if not topic:
                self._json_response(400, {"error": "topic required"})
                return
            try:
                result = asyncio.run(run_pipeline(topic))
                self._json_response(200, result)
            except Exception as e:
                self._json_response(500, {"detail": str(e)})
        elif path == "/api/title-options":
            from content_generator import generate_blog_title_options
            data = json.loads(body) if body else {}
            topic = data.get("topic", "")
            if not topic:
                self._json_response(400, {"error": "topic required"})
                return
            try:
                options = generate_blog_title_options(topic)
                self._json_response(200, {"options": options})
            except Exception as e:
                self._json_response(500, {"detail": str(e)})
        elif path == "/api/revise-newsletter":
            from content_generator import generate_newsletter_revision
            data = json.loads(body) if body else {}
            newsletter_id = data.get("newsletter_id")
            feedback = data.get("feedback", "")
            if not newsletter_id or not feedback:
                self._json_response(400, {"error": "newsletter_id and feedback required"})
                return
            try:
                conn = db.get_connection()
                nl = conn.execute("SELECT * FROM newsletters WHERE id = ?", (newsletter_id,)).fetchone()
                conn.close()
                if not nl:
                    self._json_response(404, {"error": "Newsletter not found"})
                    return
                nl = dict(nl)
                revised = generate_newsletter_revision(nl["body"], nl["persona"], feedback)
                # Save as variant
                vid = db.create_variant(
                    nl["campaign_id"], "newsletter", revised["body"],
                    title=revised["subject"], persona=nl["persona"], revision_of=newsletter_id,
                )
                self._json_response(200, {"variant_id": vid, **revised})
            except Exception as e:
                self._json_response(500, {"detail": str(e)})
        elif path == "/api/select-variant":
            data = json.loads(body) if body else {}
            variant_id = data.get("variant_id")
            if not variant_id:
                self._json_response(400, {"error": "variant_id required"})
                return
            db.select_variant(variant_id)
            self._json_response(200, {"status": "selected"})
        elif path == "/api/optimize":
            import asyncio
            from analytics import get_optimization_report
            try:
                suggestions = asyncio.run(get_optimization_report())
                self._json_response(200, {"suggestions": suggestions})
            except Exception as e:
                self._json_response(500, {"detail": str(e)})
        else:
            self._json_response(404, {"error": "Not found"})

    def _serve_file(self, filepath, content_type):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        self.wfile.write(filepath.read_bytes())

    def _json_response(self, code, data):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data, default=str).encode())

    def log_message(self, fmt, *args):
        print(f"[serve] {fmt % args}")


if __name__ == "__main__":
    server = http.server.HTTPServer(("0.0.0.0", PORT), Handler)
    print(f"NovaMind dashboard running at http://localhost:{PORT}")
    server.serve_forever()
