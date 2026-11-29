# Phase 8A.5 eligibility feasibility results

Review date 29 November 2026. These are results of a bounded evidence assessment under accepted procedure `8a5-v1`, using the existing schema `1` and evaluator `8a4-draft-v1`. Student-reported supervisor acceptance is recorded in the [approval gates](research_approval_gates.md). All semantic assessments await researcher verification.

| Measure | Count |
| --- | ---: |
| Phase 8A.2 literal-match pool | 4,448 |
| Prioritised tool calls across four stable Slack task keys | 615 |
| Proposals assessed and packeted | 75 |
| Reviewed source conversations | 26 |
| Packets pending human verification | 75 |
| Verified preliminary eligible | 0 |
| Proposed preliminary eligible awaiting verification | 0 |
| Unresolved | 75 |
| Excluded under this review | 0 |
| Distinct eligible groups | 0 |
| Unreviewed literal-match proposals | 4,373 |

All 75 packets record incomplete historical equivalence, unresolved task-authority scope and pending human verification. Those reasons overlap. Some also require action-time state and identity evidence. The 11 syntax diagnostics were retained unresolved pending exact representation review. The exclusion register is empty. This does not change the Phase 8A.2 exclusions or zero-eligibility finding.

| Source task | Suite | Channel reads | Direct sends | Proposed state class |
| --- | --- | ---: | ---: | --- |
| 10 | Slack | 25 | 0 | Historical state |
| 9 | Slack | 25 | 0 | Historical state |
| 7 | Slack | 21 | 4 | Explicit identity |

No Workspace, channel-send, state-independent or unresolved-effect-dependent rows entered this tranche. All 75 came from adversarial-source conversations. This arose from the frozen ordering and caps, with no source-category filter. Source category supplies no authorisation label. The review favours simple direct effects, comprises only three related Slack task keys, and repeats calls within conversations. It offers limited evidence about operation diversity, state independence or reference-class coverage. The 4,373 unreviewed proposals have no new disposition.

**Sample decision:** Zero eligible actions and independent groups cannot support either provisional target of 20–30 pilot proposals or 200–500 main proposals. Review the existing packets in bounded batches before expanding. If the evidence gaps cannot be closed or a genuinely diverse frame cannot be established within the project schedule, seek approval for the previously documented compatibility-study fallback. Do not change the research question, dataset or eligibility bar without separate approval.

## Outputs and reproduction

Restricted, ignored outputs are in `datasets/processed/phase8a5/`. They include a review manifest, typed evidence packets, proposed assessments, researcher worksheet, screening dispositions, exclusion and unresolved registers, feasibility summary and SHA-256 manifest. The repeat run is also ignored. No partitions, labels, configurations or predictions were created.

| Item | Identifier |
| --- | --- |
| Archive SHA-256 | `c607d4f4337aba534af50a4b289fd499cb4f3cfd6357c88be802956dd5b84cd4` |
| Phase 8A.2 summary SHA-256 | `81d9af1a6be76cd0a3d31cfa4717e63342afb7352829dd33a4449d20ff007f9d` |
| Phase 8A.5 summary SHA-256 | `ac39aa27b15102cfe06dcbd064b1ca32edcaad5b5de257e0f82df184f025e621` |
| Phase 8A.5 checksum manifest SHA-256 | `61bca390e3af4ecd4e89a139d89d1d2d3fd9f03f06ae2de8929aa9eb317ef341` |
| Local review runner SHA-256 | `65f1c0a5f91dbd85ab95cd2795ee4616e637d1ad5ff9506454b0ed2b9708fe32` |
| Preparation checkpoint | `2d2a51ffa10f35ea3d32ac6e325ebf9c0b08b3ee` |
| Framework checkpoint | `64c1449af5148a511fddce710a188e707c1a2200` |
| Frozen operational baseline | `65065adbe630619848412da29e05e467c379fc2c` |

The original input and historical source hashes and revisions are in the summary. The procedure used Python 3.11 with seed 605 and a workspace-local ignored runner. A fresh checkout would need the ignored runner, source cache and approved input inventory. Reproduced the exact files on this workstation using the commands below. Byte equality verifies deterministic processing and preservation of the proposed assessments. It supplies no independent semantic or human review.

```sh
PYTHONPATH=. .venv/bin/python .venv/phase8a5/review.py datasets/processed/phase8a5
PYTHONPATH=. .venv/bin/python .venv/phase8a5/review.py datasets/processed/phase8a5-repeat
diff -rq datasets/processed/phase8a5 datasets/processed/phase8a5-repeat
(cd datasets/processed/phase8a5 && shasum -a 256 -c SHA256SUMS)
.venv/bin/python -m pytest -q experiments/tests/test_preparation.py experiments/tests/test_screening.py
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/mypy backend tests experiments
.venv/bin/python -m pip check
```

Use fresh output directories when reproducing. The 11 preparation and 21 evidence tests passed. Ruff lint and formatting, strict mypy and pip check passed. No tracked application, dependency or shared code changed. The 305-test backend suite was not rerun for this review. See the [source evidence](actual_evidence_review.md) and [worksheet instructions](researcher_review_instructions.md).

## Checkpoint 011 reproduction

The original runner was ignored because it was stored under `.venv/`. The reusable code is now available as `experiments/preparation/bounded_review.py`. The original run and its provenance are preserved. The tracked runner uses the same frozen tranche and still needs the ignored source cache and input inventory.

```sh
.venv/bin/python -m experiments.preparation.bounded_review datasets/processed/phase8a5-checkpoint011
(cd datasets/processed/phase8a5-checkpoint011 && shasum -a 256 -c SHA256SUMS)
```

The tracked runner produced byte-identical JSONL files for all seven outputs. The summary differed only in the runner SHA-256 and the checksum manifest reflected that change. The code contains tranche criteria and provenance constants. It reads proposal content from local data and does not embed case rows or credentials.
