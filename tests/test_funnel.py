from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

from fastapi.testclient import TestClient

from app import app
from build_pages import build_pages
from funnel import PERIODS, ROOT, calculate_funnel, new_database


class FunnelTests(unittest.TestCase):
    def test_duplicate_and_invalid_events_do_not_inflate_the_funnel(self):
        with closing(new_database()) as db:
            db.executescript("""
                INSERT INTO quotes VALUES
                    (1, 'direct', '2025-03-01'), (2, 'direct', '2025-03-04'),
                    (3, 'partner', '2025-03-08'), (4, 'partner', '2025-04-01');
                INSERT INTO reservations VALUES
                    (10, 1, '2025-04-02'), (11, 1, '2025-04-20'),
                    (20, 2, '2025-03-02'), (21, 2, '2025-05-16'),
                    (30, 3, '2025-03-10'), (40, 4, '2025-04-01');
                INSERT INTO payments VALUES
                    (100, 10, '2025-04-03', 'settled'), (101, 10, '2025-04-03', 'settled'),
                    (110, 11, '2025-04-22', 'settled'), (300, 30, '2025-03-11', 'failed'),
                    (301, 30, '2025-05-16', 'settled'), (302, 30, '2025-03-09', 'settled');
            """)
            report = calculate_funnel(db, "2025-03-01", "2025-04-01", "2025-05-15")

        self.assertEqual(report["totals"], {"quoted": 3, "booked": 2, "paid": 1, "conversion_pct": 33.3})
        self.assertEqual(report["channels"][0], {
            "channel": "direct", "quoted": 2, "booked": 1, "paid": 1, "conversion_pct": 50.0,
        })

    def test_empty_period_has_no_conversion(self):
        with closing(new_database()) as db:
            report = calculate_funnel(db, "2025-01-01", "2025-02-01", "2025-05-15")
        self.assertEqual(report, {
            "totals": {"quoted": 0, "booked": 0, "paid": 0, "conversion_pct": None}, "channels": [],
        })

    def test_hosted_data_matches_local_api_for_every_period(self):
        with TemporaryDirectory() as directory, TestClient(app) as client:
            build_pages(Path(directory))
            for period in PERIODS:
                with self.subTest(period=period):
                    filename = f"{period}.json"
                    expected = (Path(directory) / filename).read_bytes()
                    self.assertEqual(expected, (ROOT / "docs" / "data" / filename).read_bytes())
                    response = client.get("/api/funnel", params={"period": period})
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.json(), json.loads(expected))
                    self.assertEqual(client.get(f"/data/{filename}").json(), response.json())
            self.assertIn("Booking Funnel Lab", client.get("/").text)
            self.assertEqual(client.get("/api/funnel?period=bad").status_code, 422)
            self.assertEqual(client.get("/data/bad.json").status_code, 404)


if __name__ == "__main__":
    unittest.main()
