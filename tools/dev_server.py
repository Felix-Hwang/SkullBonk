import base64
import os
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SNAP_DIR = Path(os.environ.get("SNAP_DIR", Path(__file__).resolve().parent.parent / ".snaps"))


class DevHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    # POST /__snap/<name> with a PNG data URL saves it for inspection outside the browser.
    def do_POST(self):
        if not self.path.startswith("/__snap/"):
            self.send_error(404)
            return
        name = Path(self.path[len("/__snap/"):]).name or "snap.png"
        body = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
        SNAP_DIR.mkdir(exist_ok=True)
        (SNAP_DIR / name).write_bytes(base64.b64decode(body.split(",", 1)[-1]))
        self.send_response(204)
        self.end_headers()


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else int(os.environ.get("PORT", 8767))
    root = sys.argv[2] if len(sys.argv) > 2 else "."
    try:
        server = ThreadingHTTPServer(("", port), partial(DevHandler, directory=root))
    except OSError as err:
        sys.exit(f"port {port} is unavailable ({err}); stop the process using it or pass another port")
    server.serve_forever()


if __name__ == "__main__":
    main()
