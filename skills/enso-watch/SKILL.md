---
name: enso-watch
description: Read public ENSO observations, historical context and authorized experience records, then produce source-linked personal briefs.
license: MIT
---

# enso-watch

`enso-watch` is a read-first Skill for the ENSO Action Commons. It helps a personal Agent compare public climate records with a user's explicitly authorized region and concern.

## Activation

Use when the user asks to understand ENSO, compare a region with historical context, monitor an authorized topic, or draft a community experience. Ask only for the region, concern, time range, timezone, check frequency and notification preference needed for the task.

## Public capabilities

- `coverage` resolves a region and reports supported hazards, sources and gaps.
- `situation` returns global ENSO context, regional observations, forecasts, official information, historical records and authorized experiences as separate states.
- `history` compares historical events and experiences with explicit applicability limits.
- `changes` compares a prior version cursor with the current public records.
- `lookup` returns a record, its source and current withdrawal status.

Every conclusion must retain the record id, version, source link, coverage period and freshness state. Distinguish observed, forecast, official alert, research, experience, scenario and action records.

## Permissions

Default to read-only. Keep `read:user-context` disabled unless the user enables it. Treat `read:user-location`, `write:user-draft`, `notify:user` and `submit:community` as separate permissions. Submitting an experience requires a fresh user confirmation.

## Safety boundaries

Do not infer causation from ENSO, turn an experience into a probability, present a scenario as a fact, or issue a migration command. Do not execute external actions. If sources conflict, show the scopes and dates side by side. If a source is missing, stale or withdrawn, say so explicitly.

## Experience drafts

Ask for necessary fields only. Create an editable local draft. Before submission, obtain separate confirmation for accuracy, anonymity, web display, translation, Agent reuse, redistribution and long-term publication. Explain that copied public versions cannot be fully recalled.

## Installation and rollback

Pin a version when installing. Show the source, license, permissions, maintainer, compatibility and integrity information. Support pause, uninstall, rollback and cache cleanup without copying user subscriptions, chats, notification settings or private experiences into a Fork.
