"""Read-only GitHub maintenance. Only numbers and trusted messages reach summaries."""

from datetime import datetime, timezone
from http.client import HTTPException
import json
import os
from pathlib import Path
import re

import contribute
from maintenance.github import GitHub, URL
from maintenance.collaboration import is_alert_issue, matches
from maintenance.review import review

SAMPLES = [
    {"number": 1, "text": "How did the 1972 collapse of Peruvian anchovy stocks affect seabirds?",
     "expect": "pe-fisheries"},
    {"number": 2, "text": "印尼 2015 年森林火灾的蔓延和干旱、烧荒有何关系？",
     "expect": "id-land-fires"},
    {"number": 3, "text": "Please change the shape of the navigation buttons.",
     "expect": None},
]


def classify(issue, tasks):
    """Return a trusted recommendation and optional local-only matching text."""
    title = issue.get("title") or ""
    body = issue.get("body") or ""
    text = title + "\n" + body
    if len(text) > 4096:
        return "长文本，请人工分诊并核对隐私", None
    if is_alert_issue(issue):
        return "维护提醒 · 核对关联运行及后续重跑结果", None
    if (contribute.CONTACT.search(text) or contribute.PHONE.search(text)
            or re.search(r"(?i)private key|password\s*[:=]|bearer\s+|密钥泄露|凭证泄露", text)):
        return "疑似敏感信息，优先人工处理，跳过模型", None
    if re.search(r"(?i)崩溃|报错|无法启动|白屏|错误|失效|故障|\b(bug|crash|error|traceback)\b", title):
        return "故障 · 核对最小复现、版本和预期结果", None
    if re.search(r"(?i)翻译|文档|错别字|\b(readme|docs?|typo|translation)\b", title):
        return "文档或翻译 · 对照两种语言和原始资料", None
    known = any(re.search(rf"(?<![a-z0-9-]){re.escape(key)}(?![a-z0-9-])", text) for key in tasks)
    source = re.search(r"https://\S+|\b10\.\d{4,9}/\S+", body)
    if "原始来源 URL 或 DOI" in body or source:
        missing = []
        if not source:
            missing.append("原始链接或 DOI")
        for label in ("覆盖区域、时间和指标", "处理步骤与单位"):
            if not re.search(rf"(?m)^### {label}[ \t]*\r?\n(?:[ \t]*\r?\n)*(?!#|_No response_)\S", body):
                missing.append(label)
        if len(re.findall(r"(?mi)^- \[x\] ", body)) < 2:
            missing.append("边界自检")
        if missing:
            return "数据线索 · 待补 " + "、".join(missing), None
        # Match only the title and coverage, without the source or template boilerplate.
        coverage = body.partition("### 覆盖区域、时间和指标")[2].partition("###")[0]
        sample = " ".join((title + " " + coverage).split())[:512]
        return "数据线索 · 人工核对授权、范围及归因", sample if not known and len(sample) >= 8 else None
    if known:
        return "已提及现有任务 · 核对新增证据及重复项", None
    sample = " ".join(text.split())[:512]
    return "待分诊 · 核对与已有任务的关联", sample if len(sample) >= 8 else None


def age_days(item, now):
    updated = datetime.fromisoformat(item["updated_at"].replace("Z", "+00:00"))
    return max(0, (now - updated).days)


def ci_line(run):
    ident = int(run["id"])
    status = run["conclusion"]
    message = {"success": "通过", "failure": "失败，请查看首个失败步骤",
               "cancelled": "已取消", "timed_out": "超时，请核对日志"}.get(status, "需人工核对")
    return f"- [贡献校验 {ident}]({URL}/actions/runs/{ident}) · {message}"


def ci_history(runs):
    seen = set()
    for run in runs:
        branch = (run["event"], (run.get("head_repository") or {}).get("id"), run["head_branch"])
        if branch in seen:
            continue
        seen.add(branch)
        if run["conclusion"] != "success":
            yield ci_line(run)


def review_gate(rules):
    # /rules/branches/main returns active rules only. Bypass actors need separate admin review.
    required = [
        rule for policy in ("review", "integrity")
        for rule in contribute.read(contribute.ROOT / f".github/main-{policy}.ruleset.json")["rules"]
    ]
    for rule in required:
        eligible = [item.get("parameters", {}) for item in rules if item["type"] == rule["type"]]
        if rule["type"] == "pull_request":
            if not any(p.get("required_approving_review_count", 0) >= 1 and p.get("require_code_owner_review")
                       and p.get("dismiss_stale_reviews_on_push") and p.get("require_last_push_approval")
                       for p in eligible):
                return False
        elif rule["type"] == "required_status_checks":
            check = rule["parameters"]["required_status_checks"][0]
            if not any(p.get("strict_required_status_checks_policy")
                       and not p.get("do_not_enforce_on_create", False)
                       and check in p.get("required_status_checks", []) for p in eligible):
                return False
        elif not eligible:
            return False
    return True


class Report:
    def __init__(self, get, now):
        self.get = get
        self.now = now
        self.tasks = contribute.load_tasks(contribute.ROOT)
        self.lines = ["## ENSO · 维护建议", "本报告只读，审核与合并由人决定。PR 标注和异常通知由独立工作流处理。", ""]
        self.pending = {}
        self.partial = False
        self.gate_missing = False

    def issue(self, item, eligible):
        number = int(item["number"])
        note, sample = classify(item, self.tasks)
        self.lines.append(f"- [Issue #{number}]({URL}/issues/{number}) · {note}")
        if eligible and sample:
            self.pending.setdefault(sample.casefold(), {"number": number, "text": sample})

    def pull(self, number, sha=None):
        try:
            note = review(self.get, number, self.tasks, sha)
        except (OSError, HTTPException, ValueError, KeyError, RecursionError):
            self.partial = True
            note = "读取不完整，请人工复核或重跑"
        self.lines.append(f"- [PR #{number}]({URL}/pull/{number}) · {note}")

    def completed(self, run):
        self.lines.append(ci_line(run))
        if run["event"] != "pull_request":
            return
        sha = run["head_sha"]
        numbers = [int(p["number"]) for p in run.get("pull_requests", [])]
        if not numbers:  # Fork workflow_run payloads can omit pull_requests.
            numbers = [int(p["number"]) for p in self.get("pulls?state=open&per_page=50")
                       if matches(p, run)]
            if len(numbers) > 1:
                self.lines.append("- 多个候选 PR，跳过自动关联，请人工检查。")
                return
        if not numbers:
            self.lines.append("- 未在最近 50 个开放 PR 中定位当前提交，手动巡检可重新检查。")
        for number in numbers[:3]:
            self.pull(number, sha)

    def check_gate(self):
        self.gate_missing = not review_gate(self.get("rules/branches/main"))
        if self.gate_missing:
            self.lines.append("**告警** · main 未检出完整的人工审批和 CI 规则，请核对仓库 Rulesets。")
        else:
            self.lines.append("main 已检出审批、CI、禁止强推及删除规则。请另查豁免名单，预期仅审核规则允许管理员豁免。")

    def scan(self, scheduled):
        items = self.get("issues?state=open&sort=updated&direction=desc&per_page=50")
        issues = [i for i in items if "pull_request" not in i]
        pulls = [i for i in items if "pull_request" in i]
        self.lines.append(f"### 最近更新的 {len(items)} 项（最多 50）· Issue {len(issues)} · PR {len(pulls)}")
        for item in issues:
            self.issue(item, not scheduled or age_days(item, self.now) < 7)
        for item in pulls[:4]:
            self.pull(int(item["number"]))
        if len(pulls) > 4:
            self.lines.append(f"- 另有 {len(pulls)-4} 个 PR 未逐项检查，见各自 CI。")
        oldest = self.get("issues?state=open&sort=updated&direction=asc&per_page=10")
        stale = [i for i in oldest if age_days(i, self.now) >= 14]
        self.lines.append(f"### 至少 14 天未更新（最多 10 项）· {len(stale)}")
        for item in stale:
            number = int(item["number"])
            self.lines.append(f"- [#{number}]({URL}/issues/{number}) · {age_days(item, self.now)} 天，核对阻塞原因")
        history = self.get("actions/workflows/contributions.yml/runs?status=completed&per_page=20")
        failures = list(ci_history(history["workflow_runs"]))
        self.lines.append(f"### 最近 20 次已完成校验中，各分支最新一次未通过 · {len(failures)}")
        self.lines.extend(failures)

    def plan(self, event, mode, off, attempt):
        if mode == "self-test":
            self.lines.append("合成自检 · 仅测试本地语义匹配，不创建社区内容。")
            items = SAMPLES
        else:
            items = list(self.pending.values())[:8]
        if off or mode == "rules":
            self.lines.append("模型已关闭 · 仅规则")
        elif event not in ("schedule", "workflow_dispatch"):
            self.lines.append("事件即时检查 · 仅规则。待分诊项可在巡检中匹配。")
        elif event == "schedule" and attempt > 1:
            self.lines.append("定时任务重跑 · 跳过重复推理，可手动选择 scan。")
        elif not items:
            self.lines.append("仅规则 · 没有符合条件的待匹配项，未调用模型。")
        else:
            self.lines.append(f"待匹配 {len(items)} 条 · 实际推理或降级结果见后续步骤。")
            if len(self.pending) > 8:
                self.lines.append(f"另有 {len(self.pending)-8} 条超出上限，请人工分诊。")
            return {"tasks": list(self.tasks.values())[:32], "items": items}
        return None


def main():
    event = os.environ["GITHUB_EVENT_NAME"]
    payload = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    mode = os.environ.get("MODE") or "scan"
    report = Report(GitHub(), datetime.now(timezone.utc))
    try:
        if event == "issues":
            report.issue(payload["issue"], False)
        elif event == "workflow_run":
            report.completed(payload["workflow_run"])
        elif event in ("schedule", "workflow_dispatch") and mode != "self-test":
            report.scan(event == "schedule")
            report.check_gate()
    except (OSError, HTTPException, ValueError, KeyError, RecursionError):
        report.partial = True
        report.lines.append("**巡检不完整** · 请核对只读权限、请求限额及网络后重跑。")
    plan = None
    if report.partial:
        report.lines.append("本次读取不完整，未执行模型步骤。")
    else:
        plan = report.plan(event, mode, os.getenv("MODEL_OFF") == "1", int(os.getenv("GITHUB_RUN_ATTEMPT", "1")))
    if plan:
        (Path(os.environ["RUNNER_TEMP"]) / "match.json").write_text(json.dumps(plan), encoding="utf-8")
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
            print("match=yes", file=out)
    summary = "\n".join(report.lines)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
        print(summary, file=out)
    print(summary)
    if report.partial or report.gate_missing or (mode == "self-test" and not plan):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
