"""Tests for the mock payment API. Run: python3 -m unittest discover -s app/tests -v"""
import json
import os
import sys
import threading
import unittest
import urllib.request
import urllib.error

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import payment_api  # noqa: E402


class PaymentApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = payment_api.make_server(port=0)  # ephemeral port
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def _get(self, path):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}") as r:
            return r.status, r.read().decode()

    def _post(self, path, obj):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}",
            data=json.dumps(obj).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def test_health_and_ready(self):
        self.assertEqual(self._get("/healthz")[0], 200)
        self.assertEqual(self._get("/readyz")[0], 200)

    def test_create_and_fetch_payment(self):
        status, body = self._post("/payments", {
            "payer": "alice@example.com", "payee": "shop@example.com",
            "amount": 499, "currency": "INR"})
        self.assertEqual(status, 201)
        self.assertEqual(body["status"], "SUCCESS")
        status, fetched = self._get(f"/payments/{body['id']}")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(fetched)["amount"], 499.0)

    def test_validation_errors(self):
        self.assertEqual(self._post("/payments", {"amount": 10})[0], 400)
        self.assertEqual(self._post("/payments", {
            "payer": "a", "payee": "b", "amount": -5})[0], 400)

    def test_metrics_endpoint(self):
        status, text = self._get("/metrics")
        self.assertEqual(status, 200)
        self.assertIn("payments_created_total", text)

    def test_unknown_payment_404(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._get("/payments/pay_missing")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
