"""Acceptance tests run on an isolated database and ephemeral loopback port."""

import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import commons as c
from server import Handler, ThreadingHTTPServer
from connectors import public


class Acceptance(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.old = c.DB
        c.DB = self.tmp / "test.sqlite3"
        self.addCleanup(setattr, c, "DB", self.old)
        c.init()

    def query(self, op, **params):
        with c.connection() as db:
            return c.query(db, op, params)

    def mutate(self, op, p, reviewer=False):
        with c.connection() as db:
            return c.story(db, op, p, reviewer)

    def seed(self, **rights):
        body = {k: "synthetic-only" for k in c.FIELDS}
        auth = {k: True for k in c.RIGHTS}
        auth.update(rights)
        return self.mutate(
            "submit",
            dict(
                body,
                region="hk",
                layer="rain",
                language="zh",
                rights=auth,
                translation="Translated test entry",
                confirm=True,
                redacted=True,
            ),
        )

    def serve(self):
        srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.url = "http://127.0.0.1:" + str(srv.server_port)
        self.env = dict(
            os.environ, ENSO_URL=self.url, ENSO_HOME=str(self.tmp / "client")
        )

    def test_tiles_and_metadata(self):
        d = self.query("atlas")
        ids = [r["id"] for r in d["records"]]
        self.assertEqual(len(set(ids)), len(ids))
        schema = json.loads((c.ROOT / "core-schema/record.json").read_text())
        for r in d["records"]:
            self.assertTrue(set(schema["required"]) <= set(r))
            self.assertIn(r["type"], schema["properties"]["type"]["enum"])
            self.assertIn(r["freshness"], ["valid", "unknown", "expired"])
            self.assertTrue(
                r.get("zh") and r.get("en") and r["url"].startswith("https://")
            )
        self.assertGreaterEqual(len([r for r in d["records"] if r.get("synthetic")]), 3)
        days = {v[0] for v in d["ocean"]["series"]}
        for tile in d["ocean"]["tiles"]:
            self.assertTrue(
                any(day <= tile["day"] and day[:2] == tile["day"][:2] for day in days)
            )
            self.assertEqual(
                tile["preliminary"], tile["url"].endswith("_preliminary.nc")
            )
            self.assertEqual(
                (c.ROOT / "app" / "tiles" / (tile["day"] + ".bin")).stat().st_size,
                1440 * 720,
            )

    def test_queries(self):
        for name in ["hk", "Hong Kong", "香港", "HongKong"]:
            self.assertEqual(self.query("coverage", region=name)["region"]["id"], "hk")
        self.assertEqual(self.query("situation", region="unknown")["status"], "outside")
        self.assertIn("observed", self.query("coverage", region="武汉")["gaps"])
        combined = self.query("situation", region="hk", layer="rain,land")
        self.assertEqual(combined["layers"], ["land", "rain"])
        self.assertIn("hk-temp", str(combined["records"]))
        self.assertIn("hk-rain", str(combined["records"]))
        self.assertNotIn("hk-rain", str(self.query("situation", region="Wuhan")))
        self.assertEqual(
            self.query("history", region="hk", context="not-found")["status"], "missing"
        )
        self.assertEqual(
            self.query("history", layer="water", start="1997-10-01", end="1997-11-30")[
                "status"
            ],
            "ok",
        )
        self.assertEqual(self.query("lookup", id="unknown")["status"], "missing")
        self.assertEqual(
            self.query("lookup", id="hk-rain", version="old")["status"], "revised"
        )

    def test_story_authorization_and_withdrawal(self):
        self.assertRaises(ValueError, self.mutate, "submit", {})
        self.assertRaises(ValueError, self.seed, accuracy=False)
        key = self.seed(web=False)
        get = lambda channel: self.query("lookup", id=key["id"], channel=channel)
        self.assertIsNone(get("agent")["current"])
        self.assertRaises(PermissionError, self.mutate, "approve", key)
        self.assertRaises(
            PermissionError, self.mutate, "mine", dict(key, token="unknown")
        )
        self.mutate("approve", key, True)
        self.assertIsNone(get("web")["current"])
        old = get("agent")["current"]
        self.assertEqual(old["en"], "Translated test entry")
        cursor = self.query("situation", region="hk")["cursor"]
        self.mutate("pause", key)
        self.assertIsNone(get("agent")["current"])
        self.mutate("edit", dict(old, token=key["token"], confirm=True, redacted=True))
        self.mutate("approve", key, True)
        self.mutate("withdraw", key)
        self.assertIsNone(self.mutate("mine", key)["body"])
        self.assertIsNone(
            self.query("lookup", id=key["id"], version=old["version"])["current"]
        )
        d = self.query("changes", region="hk", cursor=cursor)
        self.assertEqual(
            [x["kind"] for x in d["changes"]], ["withdrawn", "new", "withdrawn"]
        )
        for word in ["synthetic-only", "Translated test entry"]:
            self.assertNotIn(word, str(d))
            self.assertNotIn(word.encode(), c.DB.read_bytes())

    def test_failure_recovery_and_dedup(self):
        q = {"region": "hk", "layer": "rain"}
        cursor = self.query("situation", **q)["cursor"]
        self.assertRaises(
            ValueError, self.query, "changes", region="wuhan", cursor=cursor
        )
        before = next(r for r in c.STATIC if r["id"] == "hk-rain")
        with patch.object(public, "read_source", return_value=[]):
            public.refresh(["live"], True)
        with patch.object(public, "read_source", side_effect=OSError()):
            public.refresh(["live"], True)
        err = self.query("changes", **q, cursor=cursor)
        self.assertEqual(err["status"], "unreachable")
        self.assertTrue(err["failures"][0]["success"])
        with c.connection() as db:
            change = dict(before, en="new", zh="校订")
            c.update(db, change)
            self.assertFalse(c.update(db, change))
            c.update(db, dict(change, expires="2000-01-01"), kind="replaced")
        with patch.object(public, "read_source", return_value=[]):
            public.refresh(["live"], True)
        d = self.query("changes", cursor=cursor, **q)
        self.assertEqual(
            [x["kind"] for x in d["changes"]], ["revised", "replaced", "expired"]
        )
        self.assertEqual(d["changes"][0]["previous"]["en"], before["en"])
        self.assertEqual(
            self.query("changes", cursor=d["cursor"], **q)["status"], "unchanged"
        )

    def test_warning_partial_response_and_cancellation(self):
        self.serve()
        info = {"actionCode": "ISSUE", "issueTime": c.now(), "name": "Test"}
        detail = {
            "warningStatementCode": "WCOLD",
            "updateTime": c.now(),
            "contents": ["Synthetic warning"],
        }

        def feed(summary, details):
            responses = [c.dump({"details": details}), c.dump(summary)]
            with patch.object(public, "fetch", side_effect=responses):
                return public.refresh(["warning"], force=True)[0]

        def brief():
            out = subprocess.check_output(
                [
                    sys.executable,
                    str(c.ROOT / "skills/enso-watch/scripts/enso.py"),
                    "brief",
                    "--region",
                    "hk",
                ],
                env=self.env,
            )
            return json.loads(out)["records"]

        self.assertFalse(feed({"WCOLD": info}, [detail])["failed"])
        first = brief()[0]
        self.assertEqual(first["original"], "Synthetic warning")
        cursor = self.query("situation", region="hk")["cursor"]
        feed({"WCOLD": info}, [detail])
        self.assertEqual(
            self.query("changes", region="hk", cursor=cursor)["changes"], []
        )
        # Missing detail must not be interpreted as a cancellation.
        self.assertTrue(feed({"WCOLD": info, "WTS": info}, [detail])["failed"])
        self.assertEqual(brief()[0]["version"], first["version"])
        self.assertFalse(feed({"WCOLD": dict(info, actionCode="CANCEL")}, [])["failed"])
        self.assertNotIn(first["id"], [r["id"] for r in brief()])
        self.assertEqual(
            self.query("lookup", id=first["id"])["current"]["freshness"], "expired"
        )

    def test_pin_upgrade_rollback(self):
        from skill_release import ARCHIVE, activate

        directory = self.tmp / "host"
        versions = []
        for archive in (
            ARCHIVE.with_name("enso-watch-0.2.0.zip"),
            ARCHIVE.with_name("enso-watch-0.2.1.zip"),
            ARCHIVE,
        ):
            digest = archive.with_suffix(".zip.sha256").read_text().split()[0]
            link = activate(directory, archive, digest)
            self.assertEqual(link.resolve().name, digest)
            versions.append((archive, digest))
        self.assertRaises(
            ValueError, activate, directory, versions[0][0], versions[1][1]
        )
        link = activate(directory, *versions[1])
        self.assertIn('version: "0.2.1"', (link / "SKILL.md").read_text())
        link = activate(directory, *versions[0])
        self.assertEqual(link.resolve().name, versions[0][1])
        self.assertIn('version: "0.2.0"', (link / "SKILL.md").read_text())

    def test_published_skill(self):
        from skill_release import ARCHIVE, SKILL_FILES

        self.serve()
        meta = json.load(urlopen(self.url + "/api/skill"))
        self.assertEqual(meta["version"], c.VERSION)
        self.assertEqual(meta["url"], "/" + ARCHIVE.name)
        with zipfile.ZipFile(ARCHIVE) as z:
            self.assertEqual(
                z.namelist(), ["enso-watch/" + name for name in SKILL_FILES]
            )
            for name in z.namelist():
                self.assertEqual(z.read(name), (c.ROOT / "skills" / name).read_bytes())
            self.assertIn(
                f'version: "{c.VERSION}"', z.read("enso-watch/SKILL.md").decode()
            )
        for archive in (
            ARCHIVE.with_name("enso-watch-0.2.0.zip"),
            ARCHIVE.with_name("enso-watch-0.2.1.zip"),
            ARCHIVE,
        ):
            self.assertEqual(
                urlopen(self.url + "/" + archive.name).read(), archive.read_bytes()
            )
        bad = self.tmp / ARCHIVE.name
        bad.write_bytes(b"broken")
        bad.with_suffix(".zip.sha256").write_bytes(
            ARCHIVE.with_suffix(".zip.sha256").read_bytes()
        )
        with patch("server.ARCHIVE", bad):
            for path in ("/api/skill", meta["url"]):
                with self.assertRaises(HTTPError) as exc:
                    urlopen(self.url + path)
                self.assertEqual(exc.exception.code, 503)

    def test_limit_publication(self):
        key = self.seed(permanent=False)
        self.mutate("approve", key, True)
        with c.connection() as db:
            db.execute(
                "update stories set updated='2000-01-01' where id=?", (key["id"],)
            )
        self.assertIsNone(self.query("lookup", id=key["id"])["current"])
        self.assertEqual(self.mutate("mine", key)["state"], "paused")

    def test_http_isolation(self):
        self.serve()
        for path, code in [
            ("/.git/config", 404),
            ("/app/../server.py", 404),
            ("/api/changes?cursor=bogus", 400),
            ("/api/situation?layer=bad", 400),
        ]:
            with self.assertRaises(HTTPError) as exc:
                urlopen(self.url + path)
            self.assertEqual(exc.exception.code, code)
        with self.assertRaises(HTTPError) as exc:
            urlopen(
                Request(
                    self.url + "/api/submit",
                    data=b"{}",
                    headers={
                        "Origin": "https://example.org",
                        "X-ENSO": "1",
                        "Content-Type": "application/json",
                    },
                )
            )
        self.assertEqual(exc.exception.code, 403)

    def test_download_client_and_scheduler(self):
        self.serve()
        meta = json.load(urlopen(self.url + "/api/skill"))
        bundle = urlopen(self.url + meta["url"]).read()
        self.assertEqual(hashlib.sha256(bundle).hexdigest(), meta["sha256"])
        with zipfile.ZipFile(BytesIO(bundle)) as z:
            self.assertTrue(
                all(".sqlite" not in f and "watch.json" not in f for f in z.namelist())
            )
            z.extractall(self.tmp)
        cmd = [sys.executable, str(self.tmp / "enso-watch/scripts/enso.py")]

        def run(*args, ok=True):
            out = subprocess.run(
                cmd + list(args),
                capture_output=True,
                env=self.env,
                cwd=self.tmp,
                timeout=10,
            )
            self.assertEqual(out.returncode == 0, ok, out.stderr)
            if out.stdout:
                return json.loads(out.stdout)

        run("run", "--cycles", "1", ok=False)
        run("authorize", "--allow-checks", ok=False)
        web = json.load(urlopen(self.url + "/api/situation?region=hk&channel=web"))
        cli = run("brief", "--region", "香港")
        self.assertEqual(
            web["records"][0]["version"],
            next(
                r["version"]
                for r in cli["records"]
                if r["id"] == web["records"][0]["id"]
            ),
        )
        run(
            "authorize",
            "--region",
            "hk",
            "--every",
            "1",
            "--minutes",
            "5",
            "--allow-checks",
            "--allow-notify",
        )
        proc = subprocess.Popen(
            cmd + ["run", "--cycles", "2"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=self.env,
            cwd=self.tmp,
        )
        with c.connection() as db:
            c.update(
                db,
                dict(
                    next(r for r in c.STATIC if r["id"] == "hk-rain"),
                    en="test revision",
                ),
            )
        lines, err = proc.communicate(timeout=10)
        self.assertEqual(proc.returncode, 0, err)
        self.assertEqual(len(lines.splitlines()), 1)
        self.assertEqual(json.loads(lines)["changes"][0]["id"], "hk-rain")
        run("pause")
        run("run", ok=False)
        run("resume")
        f = self.tmp / "client/watch.json"
        f.write_text(
            json.dumps(dict(json.loads(f.read_text()), until=time.time() - 10))
        )
        run("run", ok=False)
        run("cancel")
        self.assertFalse(f.exists())


if __name__ == "__main__":
    unittest.main()
