"""Checks for the CSV loading and metric math. Run: python -m unittest"""

import tempfile
import unittest
from pathlib import Path

import aurora_analytics_dashboard as aurora

HEADER = "date,revenue,active_users,new_users,sessions,conversions,avg_session_min,pages_per_session,bounce_rate\n"


def day(n, revenue=100):
    return f"2026-11-{n:02d},{revenue},50,10,200,10,3,4,40\n"


class LoadDataTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.write(aurora.SOURCES_FILE, "source,sessions\nOrganic,30\nDirect,10\n")
        self.write(aurora.DAILY_FILE, HEADER + "".join(day(n) for n in range(1, 15)))

    def write(self, name, text):
        (self.dir / name).write_text(text, encoding="utf-8")

    def assertDataError(self, *fragments):
        with self.assertRaises(aurora.DataError) as caught:
            aurora.load_data(self.dir)
        for fragment in fragments:
            self.assertIn(fragment, str(caught.exception))

    def test_shipped_sample_data_loads(self):
        data = aurora.load_data(aurora.DATA_DIR)
        self.assertGreaterEqual(len(data["daily"]), 30)
        self.assertTrue(data["sources"])

    def test_days_are_sorted_by_date(self):
        self.write(aurora.DAILY_FILE, HEADER + "".join(day(n) for n in range(14, 0, -1)))
        dates = [d["date"] for d in aurora.load_data(self.dir)["daily"]]
        self.assertEqual(dates, sorted(dates))

    def test_missing_column_is_named(self):
        self.write(aurora.DAILY_FILE, HEADER.replace(",bounce_rate", "") + "2026-11-01,1,1,1,1,1,1,1\n")
        self.assertDataError("daily.csv", "bounce_rate")

    def test_bad_number_names_the_line(self):
        rows = [day(n) for n in range(1, 15)]
        rows[1] = "2026-11-02,abc,50,10,200,10,3,4,40\n"
        self.write(aurora.DAILY_FILE, HEADER + "".join(rows))
        self.assertDataError("daily.csv line 3")

    def test_negative_value_is_rejected(self):
        self.write(aurora.DAILY_FILE, HEADER + day(1, revenue=-5) + "".join(day(n) for n in range(2, 15)))
        self.assertDataError("line 2", "revenue")

    def test_too_few_days(self):
        self.write(aurora.DAILY_FILE, HEADER + "".join(day(n) for n in range(1, 10)))
        self.assertDataError("at least 14 days")

    def test_missing_file(self):
        (self.dir / aurora.SOURCES_FILE).unlink()
        self.assertDataError("can't read data file")

    def test_sources_need_sessions(self):
        self.write(aurora.SOURCES_FILE, "source,sessions\nOrganic,0\n")
        self.assertDataError("traffic_sources.csv")


class DataFolderTest(unittest.TestCase):
    def setUp(self):
        app, bundle = tempfile.TemporaryDirectory(), tempfile.TemporaryDirectory()
        self.addCleanup(app.cleanup)
        self.addCleanup(bundle.cleanup)
        self.app, self.bundle = Path(app.name), Path(bundle.name)
        (self.bundle / "data").mkdir()
        (self.bundle / "data" / "daily.csv").write_text("sample", encoding="utf-8")

    def test_first_run_copies_the_bundled_sample_data(self):
        folder = aurora.ensure_data_dir(self.app, self.bundle)
        self.assertEqual(folder, self.app / "data")
        self.assertEqual((folder / "daily.csv").read_text(encoding="utf-8"), "sample")

    def test_existing_data_is_left_alone(self):
        (self.app / "data").mkdir()
        (self.app / "data" / "daily.csv").write_text("mine", encoding="utf-8")
        folder = aurora.ensure_data_dir(self.app, self.bundle)
        self.assertEqual((folder / "daily.csv").read_text(encoding="utf-8"), "mine")


class MetricsTest(unittest.TestCase):
    def days(self, revenues):
        return [{"revenue": r, "sessions": 200.0, "conversions": 10.0, "active_users": 50.0,
                 "bounce_rate": 40.0} for r in revenues]

    def test_card_compares_last_7_days_with_the_7_before(self):
        card = aurora.kpi(self.days([100] * 7 + [110] * 7), "Revenue", aurora.revenue, "#000")
        self.assertEqual(card["value"], 770)
        self.assertAlmostEqual(card["delta"], 10.0)

    def test_no_previous_week_means_no_change(self):
        self.assertEqual(aurora.change(5, 0), 0.0)

    def test_rates(self):
        days = self.days([100] * 7)
        self.assertAlmostEqual(aurora.conversion_rate(days), 5.0)
        self.assertAlmostEqual(aurora.per_session("bounce_rate")(days), 40.0)
        self.assertEqual(aurora.conversion_rate([]), 0.0)


if __name__ == "__main__":
    unittest.main()
