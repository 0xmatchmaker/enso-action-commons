"""Synthetic events exercise the write paths without a GitHub credential."""

from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import Mock

from maintenance import collaboration as agent
from maintenance.triage import classify, review_gate

ROOT = Path(__file__).resolve().parents[1]
SHA = "a" * 40
ORIGINAL = "贡献原文 $(untrusted)\nAI-generated: assisted\nRefs #24, #24, #25, #26"
RUN = dict(event="pull_request", path=agent.CI, pull_requests=[{"number": 17}],
           head_sha=SHA, head_repository={"id": 1}, head_branch="feature", id=23,
           conclusion="failure", display_title="::error::not safe")
PR = dict(number=17, state="open", base={"ref": "main", "repo": {"full_name": agent.REPO}},
          head={"sha": SHA, "ref": "feature", "repo": {"id": 1}}, body=ORIGINAL)


class Collaboration(unittest.TestCase):
    def setUp(self):
        self.pr = deepcopy(PR)
        self.api = Mock(side_effect=self.get)

    def get(self, path):
        if path == "pulls/17":
            return deepcopy(self.pr)
        if path == "issues/24":
            return {"number": 24, "html_url": agent.URL + "/issues/24"}
        if path == "issues/25":
            return {"number": 25, "pull_request": {}}
        if path == "issues/26":
            raise FileNotFoundError()
        if path.startswith("pulls?"):
            return [self.pr]
        raise AssertionError(path)

    def test_metadata_only_edits_body_and_preserves_original(self):
        agent.metadata(self.api, RUN)
        method, path, fields = self.api._request.call_args.args
        self.assertEqual((method, path, list(fields)), ("PATCH", "pulls/17", ["body"]))
        self.assertTrue(fields["body"].startswith(ORIGINAL))
        footer = fields["body"][len(ORIGINAL):]
        self.assertEqual(footer.count("#24"), 1)
        self.assertIn("部分辅助", footer)
        for unexpected in ("#25", "#26", "Closes", "untrusted"):
            self.assertNotIn(unexpected, footer)
        self.pr.update(fields)
        agent.metadata(self.api, RUN)
        self.api._request.assert_called_once()

    def test_no_false_attribution_or_external_links(self):
        sample = ("<!-- AI-generated: yes -->\n```md\nIssue: #24\nAI-generated: yes\n```\n"
                  "> AI-generated: yes\nIssue: another/project#24\nIssue: https://evil.invalid/issues/24")
        self.assertEqual(agent.declarations(sample), ("unknown", []))
        self.assertEqual(agent.declarations("AI-generated: yes\nAI-generated: no"), ("unknown", []))
        footer = agent.annotate(sample, self.api)[len(sample):]
        self.assertIn("待作者确认", footer)
        self.assertIn("待补充", footer)
        self.api.assert_not_called()

    def test_only_explicit_issue_and_attribution(self):
        for name, expected in agent.ATTRIBUTION.items():
            body = f"AI-generated: {name}\r\n关联 Issue：{agent.URL}/issues/24"
            text = agent.annotate(body, self.api)
            self.assertIn(expected, text)
            self.assertIn("关联 Issue：#24", text)
        edited = text.replace("关联 Issue：" + agent.URL + "/issues/24", "Issue:")
        self.assertIn("待补充", agent.annotate(edited, self.api))

    def test_broken_markers_and_size_limits_do_not_write(self):
        for body in (agent.START, agent.START + "作者原文" + agent.END, "a"*65536):
            self.pr["body"] = body
            with self.assertRaises(ValueError):
                agent.metadata(self.api, RUN)
        self.api._request.assert_not_called()

    def test_fork_fallback_and_wrong_source(self):
        agent.metadata(self.api, dict(RUN, pull_requests=[]))
        self.api._request.assert_called_once()
        self.api.reset_mock()
        for changes in (dict(event="push"), dict(head_sha="b"*40), dict(head_branch="other"),
                        dict(head_repository={"id": 999}), dict(path="other.yml")):
            agent.metadata(self.api, dict(RUN, **changes))
        self.api._request.assert_not_called()

    def test_concurrent_edit(self):
        api = Mock(side_effect=[dict(PR, body="draft"), dict(PR, body="changed")])
        agent.metadata(api, RUN)
        api._request.assert_not_called()

    def test_owner_review_notice_only_after_success_and_no_duplicate(self):
        self.pr.update(user={"login": "0xmatchmaker"}, draft=False, comments=0)
        self.pr["head"]["repo"]["full_name"] = agent.REPO
        self.pr["body"] = agent.annotate(self.pr["body"], self.api)
        run = dict(RUN, conclusion="success")
        agent.metadata(self.api, run)
        method, path, body = self.api._request.call_args.args
        self.assertEqual((method, path), ("POST", "issues/17/comments"))
        self.assertIn("@0xmatchmaker", body["body"])
        self.assertIn(agent.URL + "/actions/runs/23", body["body"])
        self.assertNotIn("untrusted", body["body"])
        pr = dict(self.pr, comments=1)
        comment = dict(body, user={"login": agent.BOT})
        api = Mock(return_value=[comment])
        self.assertEqual(agent.owner_notice(api, pr, run), "")
        api._request.assert_not_called()

    def test_no_owner_notice_for_other_authors_forks_drafts_or_stale_heads(self):
        run = dict(RUN, conclusion="success")
        self.pr.update(user={"login": "0xmatchmaker"}, draft=False, comments=0)
        self.pr["head"]["repo"]["full_name"] = agent.REPO
        for change in (dict(draft=True), dict(user={"login": "contributor"}),
                       dict(head={"repo": {"full_name": "another/fork"}})):
            self.assertEqual(agent.owner_notice(self.api, dict(self.pr, **change), run), "")
        for status in ("failure", None, "cancelled"):
            agent.owner_notice(self.api, self.pr, dict(run, conclusion=status))
        self.api.assert_not_called()
        self.api._request.assert_not_called()
        api = Mock(return_value=dict(self.pr, head=dict(self.pr["head"], sha="b"*40)))
        agent.owner_notice(api, self.pr, run)
        api._request.assert_not_called()

    def generated_ticket(self):
        api = Mock(return_value=[])
        agent.alerts(api, dict(RUN, id=12345678901))
        return dict(api._request.call_args.args[2], user={"login": agent.BOT, "type": "Bot"})

    def test_triage_routes_generated_alert_without_treating_run_id_as_phone(self):
        ticket = self.generated_ticket()
        for body in (ticket["body"], ticket["body"].replace("\n", "\r\n")):
            note, sample = classify(dict(ticket, body=body), {})
            self.assertIn("维护提醒", note)
            self.assertIsNone(sample)

    def test_triage_keeps_privacy_checks_for_copied_or_edited_alerts(self):
        ticket = self.generated_ticket()
        body = ticket["body"]
        for change in (dict(user={"login": "contributor", "type": "User"}),
                       dict(user={"login": agent.BOT, "type": "User"}),
                       dict(pull_request={}),
                       dict(user=None), dict(title=ticket["title"] + " x@example.org"),
                       dict(body=body + "\nx@example.org"),
                       dict(body=body.replace(agent.URL, "https://example.org")),
                       dict(body=body.replace("12345678901", "11111111111", 1))):
            with self.subTest(change=change):
                note, sample = classify(dict(ticket, **change), {})
                self.assertIn("敏感", note)
                self.assertIsNone(sample)

    def test_alert_is_fixed_and_scoped(self):
        api = Mock(return_value=[])
        agent.alerts(api, RUN)
        method, path, fields = api._request.call_args.args
        self.assertEqual((method, path), ("POST", "issues"))
        self.assertIn("@0xmatchmaker", fields["body"])
        self.assertIn(agent.URL + "/actions/runs/23", fields["body"])
        self.assertNotIn("::error", str(fields))
        api.reset_mock()
        for changes in (dict(event="workflow_dispatch"), dict(path="unrelated.yml"),
                        dict(conclusion="success"), dict(conclusion="skipped")):
            agent.alerts(api, dict(RUN, **changes))
        api.assert_not_called()
        api._request.assert_not_called()

    def test_dedup_ignores_forged_markers(self):
        ticket = dict(number=8, comments=1, body=agent.ALERT, user={"login": agent.BOT})
        for actor in ("not-the-bot", agent.BOT):
            row = dict(user={"login": actor}, body="<!-- commons:run:23 -->")
            api = Mock(side_effect=[[ticket], [row]])
            agent.alerts(api, RUN)
            if actor == agent.BOT:
                api._request.assert_not_called()
            else:
                self.assertEqual(api._request.call_args.args[:2], ("POST", "issues/8/comments"))

    def test_only_admins_can_skip_review_and_nobody_can_skip_integrity(self):
        review = json.loads((ROOT / ".github/main-review.ruleset.json").read_text())
        common = json.loads((ROOT / ".github/main-integrity.ruleset.json").read_text())
        for policy in (review, common):
            self.assertEqual(policy["enforcement"], "active")
            self.assertEqual(policy["target"], "branch")
            self.assertEqual(policy["conditions"]["ref_name"], {"include": ["refs/heads/main"], "exclude": []})
        self.assertEqual(review["bypass_actors"], [
            {"actor_type": "RepositoryRole", "actor_id": 5, "bypass_mode": "always"}
        ])
        self.assertEqual([r["type"] for r in review["rules"]], ["pull_request"])
        self.assertEqual(common["bypass_actors"], [])
        self.assertCountEqual([r["type"] for r in common["rules"]],
                              ["required_status_checks", "non_fast_forward", "deletion"])
        self.assertIn("* @0xmatchmaker", (ROOT / ".github/CODEOWNERS").read_text().splitlines())
        rules = review["rules"] + common["rules"]
        self.assertTrue(review_gate(rules))
        self.assertFalse(review_gate([]))
        for i in range(len(rules)):
            self.assertFalse(review_gate(rules[:i] + rules[i+1:]))
        for key in ("require_code_owner_review", "dismiss_stale_reviews_on_push",
                    "require_last_push_approval", "required_approving_review_count"):
            changed = deepcopy(rules)
            changed[0]["parameters"][key] = 0
            self.assertFalse(review_gate(changed))
        check = next(r["parameters"] for r in rules if r["type"] == "required_status_checks")
        self.assertEqual(check["required_status_checks"], [{"context": "check", "integration_id": 15368}])
        check["required_status_checks"][0]["integration_id"] = 12345
        self.assertFalse(review_gate(rules))

    def test_direct_push_checks_same_code_on_staging_and_main(self):
        workflow = (ROOT / ".github/workflows/contributions.yml").read_text()
        self.assertIn("branches: [main, 'admin-check/**']", workflow)
        self.assertIn("python3 contribute.py check", workflow)
        self.assertIn("python3 -m unittest discover -s tests -v", workflow)

    def test_no_privileged_pr_checkout_or_repository_write(self):
        for name in ("alerts", "collaboration", "maintainer", "contributions"):
            text = (ROOT / f".github/workflows/{name}.yml").read_text()
            for forbidden in ("contents: write", "pull_request_target:", "secrets.",
                              "actions/download-artifact", "github.event.pull_request.head"):
                self.assertNotIn(forbidden, text)
            self.assertIn("persist-credentials: false", text)
            if name in ("alerts", "collaboration"):
                self.assertIn("ref: ${{ github.sha }}", text)
                self.assertEqual(text.count(": write"), 1)
                write_job, manual = text.split("  self-test:")
                self.assertIn("github.event_name == 'workflow_run'", write_job)
                self.assertIn("github.event_name == 'workflow_dispatch'", manual)
                self.assertNotIn(": write", manual)
                self.assertNotIn("github.token", manual)
            else:
                self.assertNotIn(": write", text)


if __name__ == "__main__":
    unittest.main()
