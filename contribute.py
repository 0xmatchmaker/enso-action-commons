"""Offline public contribution checks. No network, Git writes or database access."""

import argparse
from datetime import date
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import unquote, urlsplit

import commons

ROOT = Path(__file__).resolve().parent
SCOPE = ("region", "layer", "coverage")
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
CONTACT = re.compile(r"[\w.+-]+@[\w.-]+\.\w+|gh[pousr]_[\w]{20,}|github_pat_\w+")
PHONE = re.compile(r"(?:\+?\d[ -]?){10,15}\d")


def check_text(value, field):
    # Publication identifiers can contain long runs of digits.
    is_doi = value.startswith("https://doi.org/10.") and field.endswith(".source.url")
    if (
        CONTACT.search(value)
        or (not is_doi and PHONE.search(value))
        or any(unicodedata.category(c) in {"Cc", "Cs"} for c in value)
    ):
        raise ValueError(f"{field}: possible private data or control character")


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"{path}: expected a regular file")
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc


def validate(value, rule, field):
    """Apply the subset of JSON Schema used by schemas/contribution.json."""
    if "const" in rule and value != rule["const"]:
        raise ValueError(f"{field}: expected {rule['const']}")
    if "enum" in rule and value not in rule["enum"]:
        raise ValueError(f"{field}: choose from {rule['enum']}")
    if rule.get("type") == "object":
        if not isinstance(value, dict):
            raise ValueError(f"{field}: expected an object")
        missing = set(rule["required"]) - value.keys()
        extra = value.keys() - rule["properties"].keys()
        if missing:
            raise ValueError(f"{field}: missing {sorted(missing)}")
        if extra and not rule["additionalProperties"]:
            raise ValueError(f"{field}: unknown fields {sorted(extra)}")
        for key, item in value.items():
            validate(item, rule["properties"][key], f"{field}.{key}")
        if "if" in rule:
            hypothesis = rule["if"]["properties"]["evidence"]["const"]
            branch = "then" if value["evidence"] == hypothesis else "else"
            validate(value["status"], rule[branch]["properties"]["status"], f"{field}.status")
    elif rule.get("type") == "string":
        if not isinstance(value, str) or not value.strip() or value != value.strip():
            raise ValueError(f"{field}: expected nonblank, trimmed text")
        if not rule.get("minLength", 1) <= len(value) <= rule.get("maxLength", 1024):
            raise ValueError(f"{field}: invalid text length")
        if "pattern" in rule and not re.fullmatch(rule["pattern"], value):
            raise ValueError(f"{field}: invalid format")
        if rule.get("format") == "date":
            try:
                accessed = date.fromisoformat(value)
            except ValueError as exc:
                raise ValueError(f"{field}: invalid date") from exc
            if accessed > date.today():
                raise ValueError(f"{field}: future date")
        check_text(value, field)


def load_tasks(root):
    rows = read(root / "tasks/tasks.json")
    if not isinstance(rows, list) or not rows:
        raise ValueError("tasks: expected a nonempty array")
    tasks = {}
    regions = {r["id"] for r in commons.REGIONS}
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"id", *SCOPE, "zh", "en"}:
            raise ValueError("tasks: expected id, region, layer, coverage, zh, en")
        if not all(isinstance(v, str) and v.strip() for v in row.values()):
            raise ValueError("tasks: expected nonempty strings")
        for key, text in row.items():
            check_text(text, f"tasks.{key}")
        key = row["id"]
        if not re.fullmatch(SLUG, key) or key in tasks:
            raise ValueError(f"tasks: invalid or duplicate id {key}")
        if row["region"] not in regions or row["layer"] not in commons.LAYERS:
            raise ValueError(f"{key}: unknown region or layer")
        dates = row["coverage"].split("/")
        if (
            len(dates) > 2
            or dates != sorted(dates)
            or any(not re.fullmatch(r"[0-9]{4}(-(0[1-9]|1[0-2]))?", d) for d in dates)
        ):
            raise ValueError(f"{key}: invalid coverage")
        tasks[key] = row
    return tasks


def check_source(url):
    decoded = unquote(url)
    check_text(decoded, "proposal.source.url")
    parts = urlsplit(url)
    host = parts.hostname or ""
    label = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    if (
        parts.scheme != "https"
        or not re.fullmatch(rf"(?:{label}\.)+[a-z]{{2,63}}", host)
        or host.endswith((".local", ".localhost", ".internal", ".invalid", ".test", ".example"))
        or host in {"example.com", "example.net", "example.org"}
        or parts.netloc.lower() != host
        or "\\" in url
        or parts.query
        or "=" in urlsplit(decoded).fragment
    ):
        raise ValueError(
            "source.url: use a public HTTPS permalink without credentials, port or query"
        )


def normalized(value):
    return re.sub(r"[\W_]+", "", unicodedata.normalize("NFKC", value).casefold())


def check_record(record, path, tasks, schema, seen):
    validate(record, schema, "proposal")
    if record["id"] + ".json" != path.name:
        raise ValueError("id must match filename")
    task = tasks.get(record["task"])
    if not task:
        raise ValueError("unknown task")
    for key in SCOPE:
        if record[key] != task[key]:
            raise ValueError(f"{key} differs from task {task['id']}")
    check_source(record["source"]["url"])
    if not re.search(r"[\u3400-\u9fff]", record["zh"]) or not re.search("[a-zA-Z]", record["en"]):
        raise ValueError("expected Chinese and English summaries")
    for key in ("id", "zh", "en"):
        value = record[key] if key == "id" else normalized(record[key])
        if value in seen[key]:
            raise ValueError(f"duplicate {key} with {seen[key][value]}")
        seen[key][value] = record["id"]


def check_all(root=ROOT):
    tasks = load_tasks(root)
    schema = read(root / "schemas/contribution.json")
    seen = {"id": {}, "zh": {}, "en": {}}
    for item in commons.STATIC:
        seen["id"][item["id"]] = item["id"]
        for lang in ("zh", "en"):
            seen[lang][normalized(item[lang])] = item["id"]
    records = {}
    for folder in ("examples", "contributions"):
        directory = root / folder
        if directory.is_symlink() or not directory.is_dir():
            raise ValueError(f"{directory}: expected a directory")
        for path in sorted(directory.iterdir()):
            if path.name in {"README.md", ".DS_Store"} and path.is_file() and not path.is_symlink():
                continue
            if path.suffix != ".json":
                raise ValueError(f"{path}: only JSON proposals belong here")
            record = read(path)
            try:
                check_record(record, path, tasks, schema, seen)
            except ValueError as exc:
                raise ValueError(f"{folder}/{path.name}: {exc}") from exc
            records[record["id"]] = record
    if not records:
        raise ValueError("no examples or proposals found")
    return tasks, records


def template(task_id, proposal_id):
    """Prefill factual task metadata only. Never sign a contributor's declaration."""
    task = load_tasks(ROOT).get(task_id)
    if not task:
        raise ValueError("unknown task (run tasks to find an id)")
    schema = read(ROOT / "schemas/contribution.json")
    validate(proposal_id, schema["properties"]["id"], "id")
    item = {key: "" for key in schema["required"]}
    item.update(id=proposal_id, task=task_id, **{k: task[k] for k in SCOPE})
    item["source"] = {key: "" for key in schema["properties"]["source"]["required"]}
    return item


def preview(item):
    source = item["source"]
    print(f"DRAFT · {item['id']} · {item['task']} · {item['evidence']} / {item['status']}")
    print(" · ".join(item[key] for key in SCOPE))
    print(item["zh"], item["en"], sep="\n")
    print("Scope —", item["scope"])
    print("Uncertainty —", item["uncertainty"])
    print(source["publisher"], source["title"], source["url"], sep=" · ")
    print(source["locator"], source["accessed"], sep=" · ")
    print("Evidence —", source["supports"])
    print("Reuse —", item["reuse"])
    print("Local checks only. Verify source, privacy, reuse and diff before requesting consent.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("tasks", help="show gaps without an example or proposal")
    scaffold = commands.add_parser("template", help="print a blank proposal for a task")
    scaffold.add_argument("task")
    scaffold.add_argument("id")
    commands.add_parser("check", help="validate all examples and proposals")
    commands.add_parser("preview", help="print a local review draft").add_argument("id")
    args = parser.parse_args()
    try:
        if args.command == "template":
            print(json.dumps(template(args.task, args.id), ensure_ascii=False, indent=2))
            return 0
        tasks, records = check_all()
        if args.command == "tasks":
            covered = {r["task"] for r in records.values()}
            for key, row in tasks.items():
                if key not in covered:
                    print(key, *(row[k] for k in SCOPE), row["zh"], row["en"], sep=" · ")
            if len(covered) == len(tasks):
                print("No open gaps. Review existing proposals or suggest a new task.")
        elif args.command == "preview":
            if args.id not in records:
                raise ValueError("unknown proposal id (use the filename without .json)")
            preview(records[args.id])
        else:
            print(f"OK · {len(tasks)} tasks · {len(records)} example(s) and proposal(s) · offline")
    except (ValueError, OSError) as exc:
        message = str(exc).replace(str(ROOT) + "/", "")
        print(f"ERROR · {message}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
