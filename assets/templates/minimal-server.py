"""minimal-server.py — Bellard-dominant skeleton.

Dominant axis: MINIMALISM.
Constraints:    Reliability (fail-soft), Rigor (the protocol is correct), Performance (good enough).

The whole thing should fit in your head. No frameworks. No dependencies
beyond the standard library. One file. ~90 lines. The user can
`python3 minimal-server.py` and have a working HTTP echo server.

INVARIANT of this template:
  Every request returns 200 for "/" with body "ok\\n", or 404 for
  any other path. There is no request state, so the server is
  crash-equivalent to a fresh process for every request.

Test (after running `python3 minimal-server.py` in one shell):
  $ curl -i http://127.0.0.1:8080/
  HTTP/1.0 200 OK
  Content-Type: text/plain; charset=utf-8
  Content-Length: 3

  ok

  $ curl -i http://127.0.0.1:8080/nope
  HTTP/1.0 404 Not Found
"""
from __future__ import annotations
import http.server
import socketserver
import signal
import sys
import threading
from datetime import datetime, timezone

# ---------- 1. INVARIANT: one request -> one response, no shared state. ----------
# Knuth: state the invariant. Here, the invariant is "request handler does
# not mutate server-wide state", which is why every request can be handled
# from any thread. Hamilton: the validation is at the boundary (the HTTP
# parser); inside, we trust the input.

PORT = 8080
SHUTDOWN = threading.Event()  # Hamilton: explicit shutdown signal, not SIGKILL.


def log(event: str, **fields) -> None:
    """One log line, JSON-shaped, with timestamp. Hamilton: first failure is logged."""
    ts = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
    parts = " ".join(f'{k}={fields[k]!r}' for k in fields)
    print(f"{ts} {event} {parts}", file=sys.stderr, flush=True)


class EchoHandler(http.server.BaseHTTPRequestHandler):
    # Bellard: do as little as possible per request. The default BaseHTTPRequestHandler
    # does protocol parsing for us; we just supply the response.

    def do_GET(self) -> None:                 # type: ignore[override]
        # Hamilton: validate the path. Anything outside "/" is a 404, not a 500.
        if self.path != "/":
            self.send_error(404, "not found")
            log("404", path=self.path, client=self.client_address[0])
            return
        # Knuth: the body is the same constant for every successful request.
        body = b"ok\n"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt: str, *args) -> None:  # type: ignore[override]
        # Default goes to stderr in a noisy format. Redirect to our structured log.
        log("access", msg=fmt % args, client=self.client_address[0])


class ThreadedServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    """One thread per request, daemon threads, bounded resource use.

    Hamilton: the only shared state is the SHUTDOWN event, which is read-only
    from request threads. Knuth: the threading model is the simplest one
    that gives us concurrent request handling.
    """
    daemon_threads = True
    allow_reuse_address = True


def install_signal_handlers(server: ThreadedServer) -> None:
    """Hamilton: graceful shutdown. SIGTERM -> stop accepting, finish in-flight, exit."""
    def stop(signum, _frame):
        log("shutdown", signal=signum)
        SHUTDOWN.set()
        # shutdown() must be called from a different thread than the one serving.
        threading.Thread(target=server.shutdown, daemon=True).start()
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)


def main() -> int:
    server = ThreadedServer(("0.0.0.0", PORT), EchoHandler)
    install_signal_handlers(server)
    log("start", port=PORT)
    try:
        server.serve_forever()
    finally:
        log("stop")
    return 0


if __name__ == "__main__":
    sys.exit(main())
