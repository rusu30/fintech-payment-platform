#!/usr/bin/env python3
"""
Mock Payment API — Fintech Payment Platform (proof project).

WHY THIS FILE IS SIMPLE
-----------------------
This is a *mock* payment service. No real money moves, there is no UPI,
no bank, and no NPCI system here. The point of the project is the DevOps
around the app: Docker, Kubernetes, CI/CD, GitOps, monitoring, security
scanning and incident runbooks. So the app code is deliberately small and
uses only the Python standard library — zero dependencies, easy to read,
easy to explain in an interview or a client call.

ENDPOINTS
---------
GET  /healthz        Liveness probe target. Always 200 if process is up.
GET  /readyz         Readiness probe target. 200 when ready for traffic.
GET  /metrics        Prometheus-style metrics (plain text).
POST /payments       Create a mock payment. JSON body:
                     {"payer": "alice@example.com",
                      "payee": "shop@example.com",
                      "amount": 499.00, "currency": "INR"}
GET  /payments       List payments created since startup.
GET  /payments/<id>  Get one payment by id.

FAILURE MODES (for incident demos — Basics -> Find the Bottleneck -> Solution)
-----------------------------------------------------------------------------
Set the FAILURE_MODE environment variable to reproduce production problems
on purpose, then fix them using the runbooks in docs/runbooks.md:
  FAILURE_MODE=crash   App exits immediately on startup  -> CrashLoopBackOff
  FAILURE_MODE=oom     App keeps allocating memory       -> OOMKilled (137)
  FAILURE_MODE=slow    Payment creation sleeps 3 seconds -> latency alert
  FAILURE_MODE=error   Payment creation returns HTTP 500  -> error-rate alert
Unset (default) = healthy behaviour.
"""

import json
import os
import sys
import time
import uuid
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock

FAILURE_MODE = os.environ.get("FAILURE_MODE", "").strip().lower()
PORT = int(os.environ.get("PORT", "8080"))

# In-memory store. A real system would use a database; docker-compose.yml
# in this repo includes Postgres to show where it would plug in.
_payments = {}
_lock = Lock()
_metrics = Counter()
_started_at = time.time()


def log(level, message, **fields):
    """Structured JSON log line — easy for Kibana/ELK to parse."""
    entry = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
             "level": level, "service": "payment-api", "msg": message}
    entry.update(fields)
    print(json.dumps(entry), flush=True)


def create_payment(payer, payee, amount, currency="INR"):
    """Create one mock payment record. Returns (payment_dict, error_str)."""
    if not payer or not payee:
        return None, "payer and payee are required"
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return None, "amount must be a number"
    if amount <= 0:
        return None, "amount must be greater than 0"
    payment = {
        "id": "pay_" + uuid.uuid4().hex[:12],
        "payer": payer,
        "payee": payee,
        "amount": round(amount, 2),
        "currency": currency or "INR",
        "status": "SUCCESS",          # mock: every valid payment succeeds
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    with _lock:
        _payments[payment["id"]] = payment
        _metrics["payments_created_total"] += 1
        _metrics["payments_amount_total"] += payment["amount"]
    log("info", "payment created", payment_id=payment["id"],
        amount=payment["amount"], currency=payment["currency"])
    return payment, None


def metrics_text():
    """Prometheus exposition format, written by hand to avoid dependencies."""
    with _lock:
        created = _metrics["payments_created_total"]
        amount = _metrics["payments_amount_total"]
        errors = _metrics["http_errors_total"]
        requests = _metrics["http_requests_total"]
    lines = [
        "# HELP payments_created_total Mock payments created since startup.",
        "# TYPE payments_created_total counter",
        f"payments_created_total {created}",
        "# HELP payments_amount_total Total mock amount processed.",
        "# TYPE payments_amount_total counter",
        f"payments_amount_total {amount}",
        "# HELP http_requests_total HTTP requests handled.",
        "# TYPE http_requests_total counter",
        f"http_requests_total {requests}",
        "# HELP http_errors_total HTTP 5xx responses.",
        "# TYPE http_errors_total counter",
        f"http_errors_total {errors}",
        "# HELP process_uptime_seconds Seconds since process start.",
        "# TYPE process_uptime_seconds gauge",
        f"process_uptime_seconds {int(time.time() - _started_at)}",
        "",
    ]
    return "\n".join(lines)


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, content_type="application/json"):
        data = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
        with _lock:
            _metrics["http_requests_total"] += 1
            if code >= 500:
                _metrics["http_errors_total"] += 1

    def _json(self, code, obj):
        self._send(code, json.dumps(obj))

    def do_GET(self):
        if self.path == "/healthz":
            self._json(200, {"status": "ok"})
        elif self.path == "/readyz":
            # Not ready while a failure demo is forcing errors.
            if FAILURE_MODE == "error":
                self._json(503, {"status": "not ready", "reason": "FAILURE_MODE=error"})
            else:
                self._json(200, {"status": "ready"})
        elif self.path == "/metrics":
            self._send(200, metrics_text(), "text/plain; version=0.0.4")
        elif self.path == "/payments":
            with _lock:
                items = list(_payments.values())
            self._json(200, {"payments": items, "count": len(items)})
        elif self.path.startswith("/payments/"):
            pid = self.path.split("/", 2)[2]
            with _lock:
                payment = _payments.get(pid)
            if payment:
                self._json(200, payment)
            else:
                self._json(404, {"error": "payment not found", "id": pid})
        else:
            self._json(404, {"error": "not found", "path": self.path})

    def do_POST(self):
        if self.path != "/payments":
            self._json(404, {"error": "not found", "path": self.path})
            return
        if FAILURE_MODE == "slow":
            time.sleep(3)  # simulate a slow downstream dependency
        if FAILURE_MODE == "error":
            log("error", "payment failed (simulated)", failure_mode="error")
            self._json(500, {"error": "payment gateway unavailable (simulated)"})
            return
        length = int(self.headers.get("Content-Length") or 0)
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            self._json(400, {"error": "request body must be JSON"})
            return
        payment, error = create_payment(
            body.get("payer"), body.get("payee"),
            body.get("amount"), body.get("currency", "INR"))
        if error:
            self._json(400, {"error": error})
        else:
            self._json(201, payment)

    def log_message(self, fmt, *args):  # keep stdout = structured logs only
        pass


def make_server(port=PORT):
    return ThreadingHTTPServer(("0.0.0.0", port), Handler)


def main():
    if FAILURE_MODE == "crash":
        log("error", "simulated crash on startup", failure_mode="crash")
        sys.exit(1)
    if FAILURE_MODE == "oom":
        log("warn", "simulated memory leak started", failure_mode="oom")
        blob = []
        while True:  # grows until the container memory limit kills us (137)
            blob.append(bytearray(10 * 1024 * 1024))
            time.sleep(0.2)
    server = make_server()
    log("info", "payment-api listening", port=PORT, failure_mode=FAILURE_MODE or "none")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log("info", "shutting down")


if __name__ == "__main__":
    main()
