#!/usr/bin/env python3
"""Small, dependency-free checks for the static MVP."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_json(relative: str):
    path = ROOT / relative
    assert path.exists(), f"missing {relative}"
    return json.loads(path.read_text())


def main() -> None:
    observations = read_json("data/observations.json")
    sources = read_json("data/sources.json")
    changes = read_json("data/changes.json")
    experiences = read_json("data/experiences.json")
    source_ids = {item["id"] for item in sources}
    required = {"id", "region", "status", "summary", "source_id", "version", "coverage", "freshness"}
    allowed_status = {"observed", "forecast", "official_alert", "research", "experience", "scenario", "action"}

    assert len(observations) >= 3
    assert len(experiences) >= 3
    for record in observations:
        assert required <= record.keys(), record["id"]
        assert record["status"] in allowed_status
        assert record["source_id"] in source_ids
        assert record["freshness"] in {"valid", "stale", "unknown", "withdrawn"}
    for change in changes:
        assert {"id", "version", "previous_version", "scope", "kind"} <= change.keys()
    for experience in experiences:
        assert experience["kind"] == "synthetic"

    app = (ROOT / "app/index.html").read_text()
    english_app = (ROOT / "app/en.html").read_text()
    english_script = (ROOT / "app/en.js").read_text()
    script = (ROOT / "app/app.js").read_text()
    skill = (ROOT / "skills/enso-watch/SKILL.md").read_text()
    schema = read_json("contracts/public-data.schema.json")
    assert "data-query-form" in app
    assert "experience-form" in app
    assert "language-toggle" in app
    assert "Personal Agent Network" in english_app
    assert "data/observations.json" in english_script
    assert "changes.json" in script
    assert "submit:community" in skill
    assert schema["properties"]["freshness"]["enum"] == ["valid", "stale", "unknown", "withdrawn"]
    print(f"PASS observations={len(observations)} sources={len(sources)} changes={len(changes)} experiences={len(experiences)}")


if __name__ == "__main__":
    main()
