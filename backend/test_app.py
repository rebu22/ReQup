import os
import unittest
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from parser import WIB, parse_receipt

FIXED_NOW = datetime(2026, 12, 29, 10, 0, tzinfo=WIB)


class ParserTest(unittest.TestCase):
    def test_payment_out(self):
        text = (
            "Pembayaran berhasil\n"
            "Rp 18.000\n"
            "ke Kopi Kenangan\n"
            "29 Des 2026 14:32"
        )
        r = parse_receipt(text, now=FIXED_NOW)
        self.assertEqual(r["amount"], Decimal("18000"))
        self.assertEqual(r["type"], "out")
        self.assertEqual(r["merchant"], "Kopi Kenangan")
        self.assertEqual(r["category"], "Makanan & Minuman")
        self.assertEqual(r["transaction_date"].isoformat(), "2026-12-29T14:32:00+07:00")

    def test_transfer_in(self):
        text = "Kamu menerima Rp 250.000 dari Budi Santoso\n28/12/2026 09.15"
        r = parse_receipt(text, now=FIXED_NOW)
        self.assertEqual(r["amount"], Decimal("250000"))
        self.assertEqual(r["type"], "in")
        self.assertEqual(r["merchant"], "Budi Santoso")
        self.assertEqual(r["category"], "Pemasukan")

    def test_missing_amount_falls_back_to_now(self):
        r = parse_receipt("Struk tanpa nominal", now=FIXED_NOW)
        self.assertIsNone(r["amount"])
        self.assertEqual(r["transaction_date"], FIXED_NOW)


@unittest.skipUnless(os.environ.get("TEST_DATABASE_URL"), "TEST_DATABASE_URL belum diatur")
class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import psycopg
        from fastapi.testclient import TestClient

        os.environ["DATABASE_URL"] = os.environ["TEST_DATABASE_URL"]
        os.environ["API_TOKEN"] = "test-token"
        os.environ["APP_USERNAME"] = "pasya"
        os.environ["APP_PASSWORD"] = "rahasia-uji"
        schema = (Path(__file__).parent.parent / "database" / "schema.sql").read_text()
        with psycopg.connect(os.environ["TEST_DATABASE_URL"]) as conn:
            conn.execute(schema)
            conn.execute("TRUNCATE transactions RESTART IDENTITY")
            conn.commit()

        from app import app

        cls.client = TestClient(app)
        cls.headers = {"Authorization": "Bearer test-token"}

    def test_auth_required(self):
        self.assertEqual(self.client.get("/api/transactions").status_code, 401)
        self.assertEqual(
            self.client.post("/api/login", json={"username": "pasya", "password": "salah"}).status_code,
            401,
        )
        ok = self.client.post("/api/login", json={"username": "pasya", "password": "rahasia-uji"})
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.json()["token"], "test-token")

    def test_flow(self):
        out = self.client.post(
            "/api/transactions",
            headers=self.headers,
            json={"raw_text": "Pembayaran berhasil Rp 18.000 ke Kopi Kenangan 29 Des 2026 14:32"},
        )
        self.assertEqual(out.status_code, 201, out.text)
        body = out.json()
        self.assertEqual(body["amount"], 18000)
        self.assertEqual(body["type"], "out")
        self.assertFalse(body["duplicate"])

        dup = self.client.post(
            "/api/transactions",
            headers=self.headers,
            json={"raw_text": "Pembayaran berhasil Rp 18.000 ke Kopi Kenangan 29 Des 2026 14:32"},
        )
        self.assertEqual(dup.status_code, 200)
        self.assertTrue(dup.json()["duplicate"])

        inc = self.client.post(
            "/api/transactions",
            headers=self.headers,
            json={"raw_text": "Kamu menerima Rp 250.000 dari Budi 29 Des 2026 15:00"},
        )
        self.assertEqual(inc.status_code, 201, inc.text)
        self.assertEqual(inc.json()["type"], "in")

        lst = self.client.get("/api/transactions?month=2026-12", headers=self.headers)
        self.assertEqual(lst.status_code, 200)
        self.assertEqual(len(lst.json()), 2)

        summ = self.client.get("/api/summary?month=2026-12", headers=self.headers)
        self.assertEqual(summ.status_code, 200)
        s = summ.json()
        self.assertEqual(s["total_in"], 250000)
        self.assertEqual(s["total_out"], 18000)
        self.assertEqual(s["balance"], 232000)
        self.assertEqual(s["by_category"][0]["category"], "Makanan & Minuman")

        bad = self.client.post("/api/transactions", headers=self.headers, json={"raw_text": "halo"})
        self.assertEqual(bad.status_code, 422)


if __name__ == "__main__":
    unittest.main()
