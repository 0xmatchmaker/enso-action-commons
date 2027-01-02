import unittest
from build import bundle
from verify import check, data_url, result


class Outlook(unittest.TestCase):
    def setUp(self):
        self.items = {c["id"]: c for c in bundle()["cards"]}

    def test_list(self):
        self.assertEqual(len(self.items), 17)
        self.assertEqual(sum("avg" in c for c in self.items.values()), 14)
        for c in self.items.values():
            self.assertTrue(c["start"] <= c["end"] and c["next"] <= c["end"])
            self.assertTrue(all(u.startswith("https://") for u in c["urls"]))

    def test_seed(self):
        c = self.items["sea"]
        self.assertEqual([round(p, 1) for p in c["limits"]], [94.5, 508.0, 453.4, 15.6])
        self.assertEqual(
            result(c, [94] * 3 + [500] * 3 + [500] * 3 + [16] * 3)[1], True
        )
        self.assertEqual(
            result(c, [95] * 3 + [500] * 3 + [500] * 3 + [16] * 3)[1], False
        )
        with self.assertRaises(ValueError):
            result(c, [1] * 11)

    def test_future(self):
        def unexpected(url):
            raise AssertionError("network before full season")

        for c in self.items.values():
            self.assertEqual(check(c, "2027-01-02", unexpected)["status"], "pending")
        for key in ("pac", "yang"):
            self.assertEqual(
                check(self.items[key], "2027-09-01", unexpected)["status"], "manual"
            )

    def test_baseline_and_units(self):
        c = self.items["amazon"]
        self.assertIn("start=2027", data_url(c["urls"][0]))
        self.assertTrue(result(c, [c["limit"]])[1])
        self.assertFalse(result(c, [c["limit"] + 1])[1])
        x = {
            "geometry": {"coordinates": c["xy"]},
            "parameters": {"PRECTOTCORR": {"units": "mm/day"}},
            "properties": {
                "parameter": {"PRECTOTCORR": {"202701": 4, "202702": 5, "202703": 3}}
            },
        }
        run = lambda: check(c, "2027-04-06", lambda _: x)
        self.assertEqual(run()["observations"], [357])
        x["properties"]["parameter"]["PRECTOTCORR"]["202701"] = -999
        self.assertEqual(run()["status"], "incomplete")
        x["properties"]["parameter"]["PRECTOTCORR"]["202701"] = 4
        x["geometry"]["coordinates"] = [0, 0]
        self.assertEqual(run()["status"], "incomplete")

    def test_temp(self):
        c = self.items["in"]
        x = {
            "geometry": {"coordinates": c["xy"]},
            "parameters": {"T2M": {"units": "C"}},
            "properties": {
                "parameter": {"T2M": {"202701": 22, "202702": 32, "202703": 26}}
            },
        }
        r = check(c, "2027-04-30", lambda _: x)
        self.assertEqual(r["status"], "met")
        self.assertAlmostEqual(r["observations"][0], (22 * 31 + 32 * 28 + 26 * 31) / 90)


if __name__ == "__main__":
    unittest.main()
