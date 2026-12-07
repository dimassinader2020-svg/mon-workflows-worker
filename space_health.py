import http.server
import os
import signal
import subprocess
import sys
import threading


def main() -> None:
    worker = subprocess.Popen([sys.executable, "-m", "worker.entrypoints.worker"])

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"ok")

        do_HEAD = do_GET

        def log_message(self, fmt: str, *args: object) -> None:
            pass

    port = int(os.environ.get("PORT", "7860"))
    server = http.server.HTTPServer(("0.0.0.0", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    stopping = threading.Event()

    def stop(signum: int, frame: object) -> None:
        if stopping.is_set():
            return
        stopping.set()
        worker.terminate()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    code = worker.wait()
    if code != 0 and not stopping.is_set():
        sys.exit(code)
    server.shutdown()
