"""Exercise discovery, offline checks and review output on isolated copies."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import contribute as app


class Contributions(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name in ("tasks", "schemas", "examples"):
            shutil.copytree(ROOT / name, self.root / name)
        self.folder = self.root / "contributions"
        self.folder.mkdir()
        self.example = self.root / "examples/pa-low-water-2015.json"
        self.record = app.read(self.example)

    def write(self, obj, path=None):
        (path or self.example).write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")

    def test_new_proposal_is_discoverable_but_not_published(self):
        candidate = self.folder / self.example.name
        self.example.rename(candidate)
        tasks, records = app.check_all(self.root)
        self.assertEqual(records[self.record["id"]], self.record)
        self.assertIn(self.record["task"], tasks)
        self.assertNotIn(self.record["id"], {row["id"] for row in app.commons.STATIC})

    def test_valid_evidence_pairs(self):
        for kind, status in [
            ("historical", "supported"),
            ("scientific", "supported"),
            ("hypothesis", "context-only"),
        ]:
            with self.subTest(kind=kind):
                self.write(dict(self.record, evidence=kind, status=status))
                tasks, records = app.check_all(self.root)
                self.assertIn(self.record["task"], tasks)
                self.assertEqual(records[self.record["id"]]["evidence"], kind)

    def test_persistent_identifier_is_not_a_phone_number(self):
        # Synthetic identifier exercises the link parser. No network request.
        url = "https://doi.org/10.1038/s41598-020-12345-6"
        self.write(dict(self.record, source=dict(self.record["source"], url=url)))
        app.check_all(self.root)

    def test_rejects_wrong_evidence_and_scope(self):
        for field, bad in [
            ("status", "approved"),
            ("status", "context-only"),
            ("evidence", "hypothesis"),
            ("evidence", "personal"),
            ("region", "world"),
            ("layer", "sea"),
            ("task", "no-such-task"),
            ("coverage", "2016"),
            ("id", "renamed-id"),
            ("scope", "       "),
            ("uncertainty", None),
            ("source", []),
            ("reuse", "full-text"),
            ("token", "synthetic-only"),
            ("review", "approved"),
            ("zh", self.record["en"]),
            ("en", "Contact test@example.org for details."),
        ]:
            with self.subTest(field=field, value=bad):
                self.write(dict(self.record, **{field: bad}))
                with self.assertRaises(ValueError):
                    app.check_all(self.root)

    def test_requires_source_and_exact_locator(self):
        for field in ("source", "uncertainty", "scope", "reuse"):
            with self.subTest(missing=field):
                self.write({k: v for k, v in self.record.items() if k != field})
                with self.assertRaisesRegex(ValueError, field):
                    app.check_all(self.root)
        for field in self.record["source"]:
            with self.subTest(missing=field):
                source = self.record["source"].copy()
                del source[field]
                self.write(dict(self.record, source=source))
                with self.assertRaisesRegex(ValueError, field):
                    app.check_all(self.root)

    def test_bad_links_dates_and_private_material(self):
        for key, bad in [
            ("url", "http://www.nasa.gov/"),
            ("url", "https://"),
            ("url", "https://user:pass@www.nasa.gov/"),
            ("url", "https://localhost/path"),
            ("url", "https://127.0.0.1/"),
            ("url", "https://www.nasa.gov/?token=synthetic"),
            ("url", "https://www.nasa.gov/#access_token=synthetic"),
            ("url", "https://www.nasa.gov/#access_token%3Dsynthetic"),
            ("url", "https://example.com/"),
            ("accessed", "2024-02-31"),
            ("accessed", "2999-12-31"),
            ("locator", "    "),
            ("supports", "Call +1 202 555 0100 for more."),
        ]:
            with self.subTest(field=key, value=bad):
                source = dict(self.record["source"], **{key: bad})
                self.write(dict(self.record, source=source))
                with self.assertRaisesRegex(ValueError, key):
                    app.check_all(self.root)

    def test_duplicates_across_directories_and_catalogue(self):
        copy = dict(self.record, id="another-id")
        self.write(
            dict(copy, zh="不同的摘要只用于测试。", en=copy["en"].upper() + "!"),
            self.folder / "another-id.json",
        )
        with self.assertRaisesRegex(ValueError, "duplicate en"):
            app.check_all(self.root)
        self.write(dict(copy, zh=app.commons.STATIC[0]["zh"]), self.folder / "another-id.json")
        with self.assertRaisesRegex(ValueError, "duplicate zh"):
            app.check_all(self.root)

    def test_duplicate_id(self):
        self.write(self.record, self.folder / self.example.name)
        with self.assertRaisesRegex(ValueError, "duplicate id"):
            app.check_all(self.root)

    def test_duplicate_keys_malformed_json_and_unexpected_files(self):
        for bad in ('{"id":"one","id":"two"}', "{", "null", "[]"):
            with self.subTest(bad=bad):
                self.example.write_text(bad, encoding="utf-8")
                with self.assertRaises(ValueError):
                    app.check_all(self.root)
        self.write(self.record)
        (self.folder / "draft.txt").write_text("synthetic", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "only JSON"):
            app.check_all(self.root)

    def test_task_integrity(self):
        path = self.root / "tasks/tasks.json"
        tasks = app.read(path)
        for bad in [
            tasks[0],
            dict(tasks[0], id=""),
            dict(tasks[0], region="unknown"),
            dict(tasks[0], layer="bad"),
            dict(tasks[0], coverage="2025/2020"),
            dict(tasks[0], coverage="2023-13"),
        ]:
            with self.subTest(task=bad):
                self.write(tasks + [bad] if bad == tasks[0] else [bad] + tasks[1:], path)
                with self.assertRaises(ValueError):
                    app.check_all(self.root)

    def test_cli_in_clean_checkout(self):
        shutil.copytree(ROOT / "data", self.root / "data")
        for name in ("commons.py", "contribute.py"):
            shutil.copy(ROOT / name, self.root)
        db = self.root / "untouched.sqlite3"

        def run(*args, success=True):
            result = subprocess.run(
                [sys.executable, "contribute.py", *args],
                cwd=self.root,
                env=dict(os.environ, ENSO_DB=str(db)),
                text=True,
                capture_output=True,
                timeout=10,
            )
            self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertNotIn(str(self.root.resolve()), result.stderr)
            return result.stdout if success else result.stderr

        template = json.loads(run("template", "pe-fisheries", "pe-seabirds"))
        self.assertEqual(template["task"], "pe-fisheries")
        self.assertEqual(template["id"], "pe-seabirds")
        self.assertEqual(template["region"], "pe")
        self.assertFalse(template["source"]["url"])
        self.assertFalse(template["reuse"])
        self.assertEqual(list(self.folder.iterdir()), [])
        self.assertIn("unknown", run("template", "missing", "pe-seabirds", success=False))
        self.assertIn("id", run("template", "pe-fisheries", "../id", success=False))
        self.assertIn("OK", run("check"))
        self.assertNotIn(self.record["task"] + " ·", run("tasks"))
        self.assertIn(self.record["uncertainty"], run("preview", self.record["id"]))
        self.assertIn("unknown", run("preview", "missing", success=False))
        self.write(self.record, self.folder / self.example.name)
        self.assertIn("duplicate", run("check", success=False))
        self.assertFalse(db.exists())


if __name__ == "__main__":
    unittest.main()
