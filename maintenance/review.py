"""Review pull request metadata and small JSON blobs with the main-branch validator."""

import base64
import json
from pathlib import Path
import re

import contribute

ROOT = contribute.ROOT
CHECKS = [line[6:] for line in (ROOT / ".github/pull_request_template.md").read_text().splitlines()
          if line.startswith("- [ ] ")]
PROTECTED = (".github/", "maintenance/", "schemas/", "tasks/", "tests/", "contribute.py", "commons.py")


def check_blob(get, file, tasks, schema, seen):
    sha = file["sha"]
    name = file["filename"]
    if not re.fullmatch(r"[a-f0-9]{40}", sha) or not re.fullmatch(
        rf"(examples|contributions)/{contribute.SLUG}\.json", name
    ):
        return False
    blob = get(f"git/blobs/{sha}", limit=65536)
    if blob["encoding"] != "base64" or blob["size"] > 32768:
        return False
    try:
        raw = base64.b64decode(blob["content"])
        if len(raw) != blob["size"]:
            return False
        record = json.loads(raw.decode("utf-8"), object_pairs_hook=contribute.unique_keys)
        contribute.check_record(record, Path(name), tasks, schema, seen)
    except (ValueError, RecursionError, TypeError):
        return False
    return True


def review(get, number, tasks, expected_sha=None):
    pr = get(f"pulls/{number}")
    if pr["state"] != "open":
        return "已关闭，跳过"
    sha = pr["head"]["sha"]
    if expected_sha and sha != expected_sha:
        return "已有新提交，旧 CI 结果不适用于当前版本"
    body = re.sub(r"<!--.*?-->", "", pr.get("body") or "", flags=re.S)
    checked = set(re.findall(r"^- \[[xX]\] (.+?)\s*$", body, re.M))
    count = sum(line in checked for line in CHECKS)
    notes = [f"作者自检 {count}/{len(CHECKS)}（待独立复核）"]
    if pr.get("draft"):
        notes.append("草稿")
    if pr["base"]["ref"] != "main":
        notes.append("目标分支不同，需人工对照")
    if pr["changed_files"] > 50:
        return " · ".join(notes + ["超过 50 个文件，改由人工检查"])
    files = get(f"pulls/{number}/files?per_page=50")
    if len(files) != pr["changed_files"]:
        return "变更清单不完整，请重跑"
    selected = []
    for file in files:
        paths = [file["filename"], file.get("previous_filename", "")]
        if any(path.startswith(PROTECTED) for path in paths):
            notes.append("涉及工作流或校验规则，需代码审查")
        if any(path.startswith(("examples/", "contributions/")) and path.endswith(".json")
               for path in paths):
            if file["status"] in ("added", "modified"):
                selected.append(file)
            else:
                notes.append("提案移除或更名，需核对历史与引用")
    if selected:
        if not re.search(r"https://\S+|\b10\.\d{4,9}/\S+", body):
            notes.append("PR 说明缺来源链接或 DOI")
        if not any(re.search(rf"(?<![a-z0-9-]){re.escape(key)}(?![a-z0-9-])", body) for key in tasks):
            notes.append("PR 说明缺已知任务编号")
        schema = contribute.read(ROOT / "schemas/contribution.json")
        seen = {"id": {}, "zh": {}, "en": {}}
        passed = sum(check_blob(get, file, tasks, schema, seen) for file in selected[:3])
        notes.append(f"按 main 校验证据结构 {passed}/{len(selected)} 份通过（最多读 3 份）")
        if passed < len(selected):
            notes.append("未通过或未覆盖部分请用 contribute.py check 复核")
        notes.append("人工核对原文、范围、双语推断、隐私和许可")
    current = get(f"pulls/{number}")
    if current["state"] != "open" or current["head"]["sha"] != sha or current.get("body") != pr.get("body"):
        return "检查期间 PR 已变化，请重新巡检"
    return " · ".join(dict.fromkeys(notes))
