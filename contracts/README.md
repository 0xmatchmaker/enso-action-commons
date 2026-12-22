# Local API · 0.2

Run `python3 server.py`. All routes use JSON on http://127.0.0.1:8000 and disable response caching. Source updates are explicit. Public reads expose no saved agenda, draft or owner token.

| GET | Inputs | Output |
|---|---|---|
| /api/coverage | region, lang | exact ID or alias, candidates, missing local types, sources and cadence |
| /api/situation | region, lang, layer, start, end | records with global context, local gaps, cursor, provider health |
| /api/history | same filters and optional context substring | historical records, enabled examples, permitted experiences |
| /api/changes | same regional scope and cursor | ordered new, revised, expired, replaced, withdrawn events with next cursor and failures |
| /api/lookup | id, optional version | current permitted record or an empty tombstone, revision state, feedback link |
| /api/atlas | channel, lang | regions, source catalogue, shared records and ocean series |
| /api/skill | none | version, archive URL and SHA-256 |

Use lang=zh or en, channel=agent (default) or web. Filters are optional. Dates are ISO YYYY-MM-DD. Blank layer matches all. Use comma-separated layers such as rain,land for a combined watch. Layers are sea, land, rain, water, eco, impact. A watch cursor is bound to the instance, channel, region, layer and date range. Re-establish a baseline after a scope change. Check status separately from gaps. A source outage has status unreachable and may coexist with changes elsewhere. Failure to reach the service retains the last successful cursor. Revisions include before and after summaries. Experience bodies never appear in the log. Always re-check a record before reuse.

```sh
curl "http://127.0.0.1:8000/api/coverage?region=hk&lang=en"
curl "http://127.0.0.1:8000/api/situation?region=wuhan&layer=rain"
curl "http://127.0.0.1:8000/api/history?region=world&layer=water"
curl "http://127.0.0.1:8000/api/changes?region=hk"
curl "http://127.0.0.1:8000/api/lookup?id=cpc-diagnosis"
```

POST requests require JSON and X-ENSO set to 1. Use the browser for submit, mine, edit, pause and withdraw. The separate review command runs locally. The refresh route fetches only fixed public URLs and coalesces checks within one minute. The response channels are a local client contract, not a multi-user service boundary.

[Published record schema](../core-schema/record.json) · [Language and examples](../skills/enso-watch/examples/brief.md)

## Refresh and timing

Use `lookup?id=nino34` to see the week centre (`coverage`), weekly anomaly (`value`), SST (`sst`, when available), acquisition (`retrieved`), local deadline (`expires`) and `freshness`. The 10-day deadline is relative to the week centre at 00:00 UTC. An unchanged valid check can move retrieval time without revising the observation. Health reports source successes and failures independently. Expiry retains retrieval time. Check freshness even when lookup returns the current version. The atlas keeps the original weekly series and daily grids alongside the refreshed record. The Hong Kong `hk-next` record expires at the start of its target day in UTC+8.
