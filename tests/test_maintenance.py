"""Offline fixtures only. No GitHub writes, downloads, or model dependency."""

import base64
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from maintenance import match, review, triage
from maintenance.github import REPO

NOW = datetime(2026, 12, 21, tzinfo=timezone.utc)
SHA = "d" * 40
ATTACK = "untrusted-title $(touch secret) \n::error::injected\n[link](https://example.org/)"


def issue(number=9, title="Which marine species declined off Peru?", **extra):
    return dict(number=number, title=title, updated_at="2026-12-20T20:01:00Z", **extra)


def run(ident, status="failure", branch=ATTACK):
    return dict(id=ident, conclusion=status, head_branch=branch, event="pull_request", head_sha=SHA, head_repository={"id": 1})


class Maintenance(unittest.TestCase):
    def setUp(self):
        self.report = triage.Report(self.get, NOW)
        self.sample = review.ROOT / "examples/pa-low-water-2015.json"
        self.raw = self.sample.read_bytes()
        self.files = [dict(filename="examples/" + self.sample.name, status="modified", sha=SHA)]
        self.pr = dict(number=7, head={"sha": SHA, "ref": ATTACK, "repo": {"id": 1}}, state="open",
                       base={"ref": "main", "repo": {"full_name": REPO}},
                       body=ATTACK, changed_files=1)
        self.requests = []

    def get(self, path, **kwargs):
        self.requests.append(path)
        if path == "pulls/7":
            return self.pr
        if path == "pulls/7/files?per_page=50":
            return self.files
        if path == "git/blobs/" + SHA:
            return dict(encoding="base64", size=len(self.raw),
                        content=base64.b64encode(self.raw).decode())
        if path == "pulls?state=open&per_page=50":
            return [self.pr]
        raise AssertionError("unexpected endpoint")

    def test_issue_routes_without_model(self):
        for title, expected in [("Bug report", "故障"), ("数据更新失效", "故障"), ("更新文档", "文档"),
                                ("请核实 pe-fisheries", "现有任务"),
                                ("Can I email x@example.org?", "敏感")]:
            note, text = triage.classify(issue(title=title), self.report.tasks)
            self.assertIn(expected, note)
            self.assertIsNone(text)

    def test_data_form_missing_and_complete(self):
        body = ("### 原始来源 URL 或 DOI\n\nhttps://example.org\n\n"
                "### 覆盖区域、时间和指标\n\nPacific 2015\n\n"
                "### 处理步骤与单位\n\nkg\n\n- [x] 一\n- [X] 二")
        for data, expected in [(body, "人工核对"), (body.replace("kg", "_No response_"), "处理步骤"),
                               (body.replace("https://example.org", ""), "原始链接")]:
            note, text = triage.classify(issue(body=data), self.report.tasks)
            self.assertIn(expected, note)
            if data == body:
                self.assertIn("Pacific 2015", text)
                self.assertNotIn("https://", text)
            else:
                self.assertIsNone(text)

    def test_untrusted_text_is_never_rendered(self):
        self.report.issue(issue(title=ATTACK), False)
        self.report.completed(run(14))
        self.assertEqual(len(self.report.pending), 0)
        summary = "\n".join(self.report.lines)
        self.assertIn("PR #7", summary)
        self.assertIn("1/1 份通过", summary)
        self.assertIn("0/3", summary)
        for unsafe in ("untrusted-title", "::error", "touch secret", "example.org"):
            self.assertNotIn(unsafe, summary)

    def test_same_sha_other_fork_is_not_evidence(self):
        self.report.completed(dict(run(12), head_repository={"id": 2}))
        self.assertNotIn("pulls/7", self.requests)
        self.assertNotIn("PR #7", str(self.report.lines))

    def test_valid_and_invalid_evidence(self):
        self.pr["body"] = ("pa-shipping-2015 https://example.org\n" +
                           "\n".join("- [x] " + s for s in review.CHECKS))
        self.report.pull(7)
        self.assertIn("3/3", self.report.lines[-1])
        self.assertNotIn("缺已知任务", self.report.lines[-1])
        for raw in (self.raw.replace(b'"locator"', b'"missing"'), b'{"id":0,"id":1}',
                    b'["junk"]', b"!" * 32769, b"not json"):
            self.raw = raw
            self.report.pull(7)
            self.assertIn("0/1 份通过", self.report.lines[-1])

    def test_does_not_follow_blob_or_filenames(self):
        self.files[0].update(filename="contributions/../../.env.json", sha="https://example.org")
        self.report.pull(7)
        self.assertIn("0/1", self.report.lines[-1])
        self.assertEqual(self.requests, ["pulls/7", "pulls/7/files?per_page=50", "pulls/7"])

    def test_stale_run_and_change_to_validator(self):
        self.report.pull(7, "0" * 40)
        self.assertIn("已有新提交", self.report.lines[-1])
        self.files[0]["filename"] = ".github/workflows/maintainer.yml"
        self.report.pull(7)
        self.assertIn("代码审查", self.report.lines[-1])
        self.assertNotIn("git/blobs/" + SHA, self.requests)

    def test_scan_budget_dedup_recency_and_manual_override(self):
        rows = [issue(n, f"Something new offshore {n} " + "x"*900) for n in range(10)]
        old = issue(11)
        old["updated_at"] = "2026-11-01T20:01:00Z"
        def get(path):
            if "direction=asc" in path:
                return [old]
            if "direction=desc" in path:
                return [old, *rows, rows[0]]
            return {"workflow_runs": [run(17, "success"), run(15), run(11, branch="other")]}
        report = triage.Report(get, NOW)
        report.scan(True)
        self.assertEqual(len(report.pending), 10)
        self.assertIn("49 天", "\n".join(report.lines))
        self.assertNotIn("校验 15", "\n".join(report.lines))
        self.assertIn("校验 11", "\n".join(report.lines))
        for args in [("issues", "scan", False, 1), ("schedule", "scan", False, 2),
                     ("workflow_dispatch", "rules", False, 1), ("workflow_dispatch", "self-test", True, 1)]:
            self.assertIsNone(report.plan(*args))
        plan = report.plan("schedule", "scan", False, 1)
        self.assertEqual(len(plan["items"]), 8)
        self.assertEqual(len(plan["items"][0]["text"]), 512)
        report = triage.Report(get, NOW)
        report.scan(False)
        self.assertEqual(len(report.pending), 11)

    def test_empty_scan_and_explicit_self_test(self):
        self.assertIsNone(self.report.plan("workflow_dispatch", "scan", False, 1))
        batch = self.report.plan("workflow_dispatch", "self-test", False, 1)
        self.assertEqual(len(batch["items"]), 3)
        self.assertEqual(self.requests, [])

    def test_failure_never_becomes_evidence_pass(self):
        with patch.object(self.report, "get", side_effect=TimeoutError(ATTACK)):
            self.report.pull(7)
        self.assertTrue(self.report.partial)
        self.assertNotIn("通过", self.report.lines[-1])
        self.assertNotIn("::error", self.report.lines[-1])

    def test_semantic_matching_rejects_uncertain_results(self):
        self.assertIsNone(match.select([0.1, 0.05, 0.3, 0.1]))
        self.assertIsNone(match.select([0.71, 0.7, 0.72, 0.56]))
        self.assertEqual(match.select([0.3, 0.2, 0.8, 0.6]), 1)

    def test_corrupt_model_fails_closed_before_import(self):
        with tempfile.TemporaryDirectory() as tmp, patch("subprocess.run") as download:
            (Path(tmp) / "model.onnx").write_bytes(b"wrong")
            with self.assertRaises(ValueError):
                match.assets(Path(tmp))
            download.assert_not_called()


if __name__ == "__main__":
    unittest.main()
