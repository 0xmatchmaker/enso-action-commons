"""Offline regressions for upgrades, provider checks and local day boundaries."""

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import commons as c
from connectors import public
from connectors.weekly import parse_week


# Synthetic rows in NOAA's fixed-column format.
WEEK = b" 16DEC2026     28.8 6.0     30.1 4.9     30.2 3.6     29.9 1.4"
NEXT = WEEK.replace(b"16DEC", b"23DEC").replace(b"30.2 3.6", b"29.8 3.1")
OLD = WEEK.replace(b"16DEC", b"09DEC")


class Refresh(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.at = "2026-12-23T01:00:00+00:00"
        # Keep the upgrade scenario reproducible after future snapshot releases.
        snapshot = c.weekly_record(*parse_week(WEEK.decode()))
        for obj, key, val in (
            (c, "WEEKLY", snapshot),
            (c, "STATIC", [r for r in c.STATIC if r["id"] != "nino34"] + [snapshot]),
            (c, "DB", Path(tmp.name) / "data.sqlite3"),
            (c, "now", lambda: self.at),
        ):
            mock = patch.object(obj, key, val)
            mock.start()
            self.addCleanup(mock.stop)
        c.init()

    def lookup(self, rid="nino34"):
        with c.connection() as db:
            return c.query(db, "lookup", {"id": rid})["current"]

    def feed(self, data, name="weekly"):
        with patch.object(public, "fetch", return_value=data):
            return public.refresh([name], True)[0]

    def seed_old(self):
        old = dict(c.weekly_record("2026-12-09", 3.6, 30.2), expired=True)
        old.pop("sst")
        with c.connection() as db:
            c.update(db, old, "2026-12-15T00:00:00Z")

    def test_offline_upgrade_replaces_old_expired_install(self):
        self.seed_old()
        c.init()
        r = self.lookup()
        self.assertEqual((r["coverage"], r["freshness"]), ("2026-12-16", "valid"))
        self.assertEqual(r["retrieved"], c.OCEAN["weekly_retrieved"])
        self.assertEqual(r["expires"], "2026-12-26T00:00:00+00:00")
        c.init()
        self.assertEqual(self.lookup(), r)

    def test_matching_feed_repairs_stale_cache_even_without_restart(self):
        self.seed_old()
        self.assertIsNone(self.feed(WEEK)["failed"])
        self.assertEqual(self.lookup()["coverage"], "2026-12-16")
        self.assertEqual(self.lookup()["freshness"], "valid")

    def test_refresh_recheck_and_same_week_correction(self):
        self.assertIsNone(self.feed(WEEK + b"\n" + NEXT)["failed"])
        r = self.lookup()
        self.assertEqual(
            (r["coverage"], r["value"], r["sst"]), ("2026-12-23", 3.1, 29.8)
        )
        self.at = "2026-12-24T01:00:00+00:00"
        self.assertEqual(self.feed(NEXT)["success"], self.at)
        self.assertEqual(self.lookup(), dict(r, retrieved=self.at))
        self.feed(NEXT.replace(b"3.1", b"3.0"))
        revised = self.lookup()
        self.assertNotEqual(revised["version"], r["version"])
        c.init()
        self.assertEqual(self.lookup(), revised)

    def test_same_date_revised_live_value_survives_init(self):
        self.feed(WEEK.replace(b"3.6", b"3.4"))
        revised = self.lookup()
        c.init()
        self.assertEqual(self.lookup(), revised)
        self.assertEqual(revised["value"], 3.4)

    def test_empty_malformed_future_and_regression_do_not_report_success(self):
        success = self.feed(NEXT)["success"]
        saved = self.lookup()
        self.at = "2026-12-24T02:00:00+00:00"
        for bad in (
            b"",
            b"\n",
            b"<html>",
            NEXT[:-4],
            NEXT.replace(b"29.8", b"99.9"),
            NEXT.replace(b"23DEC", b"30DEC"),
            WEEK,
            OLD,
        ):
            with self.subTest(data=bad):
                h = self.feed(bad)
                self.assertEqual((h["success"], h["failed"]), (success, self.at))
                self.assertEqual(self.lookup(), saved)
        with patch.object(public, "read_source", return_value=[]):
            self.assertTrue(public.refresh(["weekly"], True)[0]["failed"])
        self.assertIsNone(self.feed(NEXT)["failed"])

    def test_offline_retains_last_good_and_expiry_does_not_retrieve(self):
        self.feed(NEXT)
        r = self.lookup()
        with patch.object(public, "fetch", side_effect=OSError()):
            self.assertTrue(public.refresh(["weekly"], True)[0]["failed"])
        self.assertEqual(self.lookup(), r)
        self.at = r["expires"]
        self.assertTrue(self.feed(NEXT)["failed"])
        expired = self.lookup()
        self.assertEqual(expired["freshness"], "expired")
        self.assertEqual(expired["retrieved"], r["retrieved"])
        self.assertEqual(expired["coverage"], r["coverage"])
        self.assertTrue(self.feed(NEXT)["failed"])
        c.init()
        self.assertEqual(self.lookup(), expired)

    def test_cpc_negative_anomaly_without_separator(self):
        self.assertEqual(
            parse_week("02SEP1981 20.6-0.1 24.8-0.1 26.5-0.2 28.3-0.3"),
            ("1981-09-02", -0.2, 26.5),
        )

    def forecast(self, dates):
        rows = [
            dict(
                forecastDate=d,
                forecastMintemp=dict(value=i + 15),
                forecastMaxtemp=dict(value=i + 20),
            )
            for i, d in enumerate(dates)
        ]
        return self.feed(
            c.dump(dict(weatherForecast=rows, updateTime=self.at)), "outlook"
        )

    def test_hko_today_first_and_tomorrow_first(self):
        self.at = "2026-12-22T16:01:00+00:00"  # 00:01 on 23 Dec in Hong Kong
        for dates, low in [
            (["20261223", "20261224"], 16),
            (["20261224", "20261225"], 15),
        ]:
            self.assertFalse(self.forecast(dates)["failed"])
            r = self.lookup("hk-next")
            self.assertEqual(r["coverage"], "2026-12-24")
            self.assertIn(f"{low}–", r["en"])
        self.at = "2026-12-23T16:00:00+00:00"
        self.assertEqual(self.lookup("hk-next")["freshness"], "expired")

    def test_hko_missing_or_duplicate_next_day(self):
        self.forecast(["20261224"])
        old = self.lookup("hk-next")
        for dates in ([], ["20261223"], ["20261224", "20261224"]):
            self.assertTrue(self.forecast(dates)["failed"])
            self.assertEqual(self.lookup("hk-next"), old)
