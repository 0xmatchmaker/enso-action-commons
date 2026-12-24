"""Trusted main only. Never execute, render, or follow links in incoming PR text."""

import json
import os
from pathlib import Path
import re
import sys

from maintenance.github import GitHub, REPO, URL

CI = ".github/workflows/contributions.yml"
WATCHED = {CI, ".github/workflows/maintainer.yml", ".github/workflows/collaboration.yml"}
BOT = "github-actions[bot]"
ALERT = "<!-- commons:alerts:v1 -->"
ALERT_TITLE = "维护提醒 · GitHub Actions 异常"
START = "<!-- commons:metadata:v1 -->"
END = "<!-- /commons:metadata -->"
ATTRIBUTION = {
    "yes": "是（作者声明）", "assisted": "部分辅助（作者声明）",
    "no": "否（作者声明）", "unknown": "待作者确认",
}
MISSING = "待补充（请在原文填写 Issue: #编号）"
BLOCK = re.compile(
    re.escape(START) + r"\r?\n\*\*协作助手自动标注\*\* · AI 生成：(?:"
    + "|".join(map(re.escape, ATTRIBUTION.values()))
    + r")  \r?\n关联 Issue：(?:" + re.escape(MISSING)
    + r"|#[0-9]+(?:、#[0-9]+){0,4})\r?\n" + re.escape(END)
)
REFERENCE = re.compile(
    r"^(?:[-*] )?(?:issues?|related issues?|refs?|fix(?:es|ed)?|clos(?:e[sd]?)|"
    r"resolv(?:e[sd]?)|关联(?:\s*issue)?|对应\s*issue)\s*[:：]?\s*"
    r"((?:#[1-9][0-9]{0,8}(?:[ ,，、\t]+|$)){1,5})$", re.I
)


def number(value):
    if type(value) is not int or value < 1:
        raise ValueError("invalid numeric id")
    return value


def declarations(body):
    # Only explicit standalone fields count. Ignore comments, quotes and code samples.
    visible = re.sub(r"<!--.*?(?:-->|\Z)", "", body, flags=re.S)
    declared, refs = set(), {}
    fence = None
    for line in visible.splitlines():
        if line.startswith(("    ", "\t")):
            continue
        line = line.strip()
        if line.startswith(("```", "~~~")):
            if fence is None:
                fence = line[:3]
            elif line.startswith(fence):
                fence = None
            continue
        if fence or line.startswith(">"):
            continue
        field = re.fullmatch(r"AI-generated\s*[:：]\s*(yes|no|assisted|unknown)", line, re.I)
        if field:
            declared.add(field[1].lower())
        ref = REFERENCE.fullmatch(line.replace(URL + "/issues/", "#"))
        if ref:
            for value in re.findall(r"#([0-9]+)", ref[1]):
                refs[int(value)] = None
    return (declared.pop() if len(declared) == 1 else "unknown"), list(refs)[:5]


def annotate(body, api):
    if START in body or END in body:
        if body.count(START) != 1 or body.count(END) != 1 or not BLOCK.search(body):
            raise ValueError("unexpected managed text")
    source = BLOCK.sub("", body)
    ai, refs = declarations(source)
    valid = []
    for ref in refs:
        try:
            issue = api(f"issues/{ref}")
        except FileNotFoundError:
            continue
        if "pull_request" not in issue and issue["number"] == ref and issue["html_url"] == f"{URL}/issues/{ref}":
            valid.append(f"#{ref}")
    block = (f"{START}\n**协作助手自动标注** · AI 生成：{ATTRIBUTION[ai]}  \n"
             f"关联 Issue：{'、'.join(valid) or MISSING}\n{END}")
    result = BLOCK.sub(lambda _: block, body) if START in body else body + ("\n\n" if body else "") + block
    if len(result.encode("utf-8")) > 65536:
        raise ValueError("body too long")
    return result


def matches(pr, run):
    return (pr["state"] == "open" and pr["base"]["repo"]["full_name"] == REPO
            and pr["base"]["ref"] == "main" and pr["head"]["sha"] == run["head_sha"]
            and pr["head"]["ref"] == run["head_branch"]
            and pr["head"]["repo"] and run["head_repository"]
            and pr["head"]["repo"]["id"] == run["head_repository"]["id"])


def owner_notice(api, pr, run):
    """A PR author cannot receive their own CODEOWNERS review request."""
    if (run.get("conclusion") != "success" or pr.get("draft", True)
            or pr["user"]["login"] != "0xmatchmaker"
            or pr["head"]["repo"]["full_name"] != REPO
            or not re.fullmatch("[0-9a-f]{40}", run["head_sha"])):
        return ""
    ident = number(pr["number"])
    path = f"issues/{ident}/comments"
    marker = f"<!-- commons:owner-review:{run['head_sha']} -->"
    page = max(1, (pr["comments"] + 99) // 100)
    recent = api(f"{path}?per_page=100&page={page}") if pr["comments"] else []
    if any(c["user"]["login"] == BOT and marker in c["body"] for c in recent):
        return ""
    latest = api(f"pulls/{ident}")
    if not matches(latest, run) or latest["draft"] or latest["comments"] != pr["comments"]:
        return ""
    link = f"{URL}/actions/runs/{number(run['id'])}"
    message = (f"@0xmatchmaker PR #{ident} 的[贡献检查]({link})已通过。"
               "请核对独立人工审核状态。作者不能批准自己的 PR。")
    api._request("POST", path, {"body": message + "\n" + marker})
    return " · 已提醒作者核对独立审核"


def metadata(api, run):
    if run["event"] != "pull_request" or run["path"] != CI:
        return "跳过非贡献事件"
    candidates = [number(pr["number"]) for pr in run.get("pull_requests", [])]
    if not candidates:
        # Fork events can omit the PR list. Never trust a branch name or CI artifact as an ID.
        candidates = [number(pr["number"]) for pr in api("pulls?state=open&base=main&per_page=50")
                      if matches(pr, run)]
    if not candidates:
        return "未找到仍指向此提交的开放 PR，未写入"
    if len(candidates) != 1:
        raise ValueError("no unique PR")
    endpoint = f"pulls/{candidates[0]}"
    pr = api(endpoint)
    if not matches(pr, run):
        return "跳过非 main、已关闭或提交已更新的 PR"
    body = pr.get("body") or ""
    updated = annotate(body, api)
    if body == updated:
        return "标注已是最新，未重复写入" + owner_notice(api, pr, run)
    current = api(endpoint)
    if not matches(current, run) or current.get("body") != pr.get("body"):
        return "检查期间内容已变，交给最新事件处理"
    api._request("PATCH", endpoint, {"body": updated})
    return f"PR #{candidates[0]} 已更新标注" + owner_notice(api, current, run)


def alert_marker(ident):
    return f"<!-- commons:run:{ident} -->"


def alert_text(ident):
    return (f"@0xmatchmaker 请检查异常运行 [Actions #{ident}]({URL}/actions/runs/{ident})。\n"
            + alert_marker(ident))


def is_alert_issue(issue):
    """Recognize the exact alert template before checking for phone numbers."""
    author = issue.get("user") or {}
    if (author.get("login") != BOT or author.get("type") != "Bot"
            or issue.get("title") != ALERT_TITLE or "pull_request" in issue):
        return False
    body = (issue.get("body") or "").replace("\r\n", "\n")
    match = re.search(r"<!-- commons:run:([1-9][0-9]{0,19}) -->\Z", body)
    return match is not None and body == ALERT + "\n" + alert_text(int(match[1]))


def alerts(api, run):
    status = run["conclusion"]
    eligible = status in {"failure", "timed_out", "action_required", "startup_failure", "stale"}
    if not (eligible or status == "cancelled" and run["path"] == CI):
        return "无需提醒"
    if run["path"] not in WATCHED or run["event"] == "workflow_dispatch":
        return "跳过未订阅流程及手动演练"
    ident = number(run["id"])
    marker = alert_marker(ident)
    text = alert_text(ident)
    rows = api("issues?state=open&creator=github-actions%5Bbot%5D&per_page=50")
    ticket = next((item for item in rows if item["user"]["login"] == BOT and
                   "pull_request" not in item and (item.get("body") or "").startswith(ALERT)), None)
    if ticket is None:
        api._request("POST", "issues", {"title": ALERT_TITLE, "body": ALERT + "\n" + text})
    else:
        path = f"issues/{number(ticket['number'])}/comments"
        page = max(1, (ticket["comments"] + 99) // 100)
        recent = api(f"{path}?per_page=100&page={page}") if ticket["comments"] else []
        if marker in ticket["body"] or any(row["user"]["login"] == BOT and marker in row["body"] for row in recent):
            return "已提醒，跳过重复事件"
        api._request("POST", path, {"body": text})
    return f"已向仓库所有者发出运行 #{ident} 的 GitHub 提醒"


def self_test(is_alert):
    def offline(path):
        if path == "issues/24":
            return {"number": 24, "html_url": URL + "/issues/24"}
        raise ValueError("unexpected request")

    if is_alert:
        if alerts(offline, {"path": CI, "event": "workflow_dispatch", "conclusion": "failure"}) != "跳过未订阅流程及手动演练":
            raise ValueError("manual event was not suppressed")
    else:
        body = annotate("AI-generated: yes\nIssue: #24", offline)
        if "是（作者声明）" not in body or "关联 Issue：#24" not in body or annotate(body, offline) != body:
            raise ValueError("unexpected metadata")
    return "合成自检通过，未写入 GitHub"


def main():
    event = os.environ["GITHUB_EVENT_NAME"]
    is_alert = "--alerts" in sys.argv
    if event == "workflow_dispatch":
        return self_test(is_alert)
    data = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
    repo = data["repository"]
    if (event != "workflow_run" or repo["full_name"] != REPO or repo["visibility"] != "public"
            or os.environ["GITHUB_REF"] != "refs/heads/main"):
        raise ValueError("unexpected context")
    return (alerts if is_alert else metadata)(GitHub(), data["workflow_run"])


if __name__ == "__main__":
    try:
        result = main()
    except Exception as exc:
        # API errors may contain user text or credentials.
        sys.exit(f"协作处理未完成，请核对事件、标注格式及权限 ({type(exc).__name__})")
    print(result)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
        print(result, file=out)
