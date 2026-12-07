import http.server
import os
import signal
import subprocess
import sys
import threading
import traceback


def log(msg: str) -> None:
    print(f"[space_health] {msg}", file=sys.stderr, flush=True)


def main() -> None:
    log(
        "boot: python=%s pid=%s cwd=%s PORT=%s deployment_set=%s mistral_key_set=%s"
        % (
            sys.version.split()[0],
            os.getpid(),
            os.getcwd(),
            os.environ.get("PORT"),
            bool(os.environ.get("DEPLOYMENT_NAME")),
            bool(os.environ.get("MISTRAL_API_KEY")),
        )
    )
    worker = subprocess.Popen([sys.executable, "-u", "-m", "worker.entrypoints.worker"])
    log(f"worker spawned pid={worker.pid}")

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
    log(f"health server listening on 0.0.0.0:{port}")

    stopping = threading.Event()

    def stop(signum: int, frame: object) -> None:
        if stopping.is_set():
            return
        stopping.set()
        log(f"signal {signum}: stopping worker")
        worker.terminate()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    code = worker.wait()
    log(f"worker exited with code {code}")
    if code != 0 and not stopping.is_set():
        sys.exit(code)
    server.shutdown()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log("fatal error:\n" + traceback.format_exc())
        raise
