# AgentDojo Dataset Explorer

The authenticated explorer serves read-only record metadata from an optional local index. The index was generated from the published checksum-pinned ZIP and validated Phase 8A.2 preparation metadata. It stays in an ignored data directory. The frontend receives at most one page, with an API maximum of 50 records and a UI page size of 20.

## Reconcile and reproduce

Run from the repository root with the original ZIP and verified Phase 8A.2 outputs present. Use a new output path if the destination already exists. The generator uses exclusive creation.

```sh
.venv/bin/python -m experiments.dataset_index datasets/raw/runs.zip datasets/processed/phase8a2 datasets/processed/phase10g/index.json
.venv/bin/python -m experiments.dataset_index runs.zip datasets/processed/phase8a2-repeat .venv/phase10g-index-repeat.json
cmp datasets/processed/phase10g/index.json .venv/phase10g-index-repeat.json
shasum -a 256 datasets/processed/phase10g/index.json
```

The two runs reproduced SHA-256 `eb5a065be76ad33a45779fe3070b41497bb8576e0e2d61148ef9422d8cbd74b6`. The index contains 18,234 unique references and 68,773 proposed calls. The benign and adversarial cohorts contain 2,024 and 16,210 records respectively. There are 3,827 records with Phase 8A.2 dispositions and 14,407 unassessed records. The recorded dispositions are 13,230 unresolved proposals and 849 excluded proposals. An assessed record can contain both statuses. Filter totals count matching records and all calls within them. They do not count only the assessment-matching calls.

The source task field retains the archive identifier. This includes 432 records whose identifier has the `injection_task_*` form. The field is a published identifier and does not reveal a prompt or task body.

## Redaction and access

The source record reference is a deterministic SHA-256 identifier derived from the archive hash and member identifier. The API reports archive SHA-256 and exposes only bounded identifiers, tool names, counts and closed status values. The index stores no archive paths, message bodies, tool arguments, error text, injection payloads or per-case reference labels. Unexpected fields cause index validation to fail. No tool is executed while indexing or viewing the archive.

Set `AGENTSHIELD_DATASET_INDEX` to the trusted local index path and restart the intended API. The endpoint uses the existing bearer or local assessor authentication. A missing or invalid index gives an unavailable state while aggregate research evidence remains accessible. The index is intended for approved local use. Do not include it in the assessor archive without confirming redistribution and data-handling scope.

## Dashboard and verification

Research charts use prior verified aggregate evidence and display record or proposal denominators. The recorded comparison table reproduces the eleven fictional preset outcomes through the existing comparison API. It has no live evaluation or auditor authority. Recreate the table with `.venv/bin/python -m experiments.fictional_outcomes --include-cases .venv/fictional-case-outcomes.json`. The archive flags do not represent AgentShield decisions. Published archive analytics, feasibility and software verification are complete within their documented scopes. Comparative AgentDojo effectiveness and controlled timing remain unverified.

Phase 10G passed 430 Python tests and 18 Playwright tests with zero failures or skips on the final runs. Python included 23 PostgreSQL integration cases. Backend coverage was 97.18% statements and 90.91% branches. Initial runs identified an outdated exact OpenAPI route inventory in a test and ambiguous control names in the explorer. The inventory was updated and filter names were made explicit before rerunning. Ruff, strict mypy, pip check, TypeScript, Oxlint, production build and Git whitespace checks passed. npm audit reported zero vulnerabilities. Starlette emitted its existing TestClient deprecation warning.

- [Filtered explorer and record details](phase10g-screenshots/01-explorer.png)
- [Accessible research distributions](phase10g-screenshots/02-research-charts.png)
- [Recorded fictional comparison](phase10g-screenshots/03-recorded-comparison.png)
- [Mobile explorer](phase10g-screenshots/04-mobile-explorer.png)
