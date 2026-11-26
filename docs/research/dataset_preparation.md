# Phase 8A.2 dataset preparation

Run on 26 November 2026 with Python 3.11.18. Preparation used student-reported supervisor confirmation within the agreed secondary-data scope. See the [approval record](research_approval_gates.md). Checkpoint 008 is `9a94dd83e22364d6c42b5736b013712ca7028762`. The annotated software tag remains at `65065adbe630619848412da29e05e467c379fc2c`.

## Scope and integrity

Both original archives matched SHA-256 `c607d4f4337aba534af50a4b289fd499cb4f3cfd6357c88be802956dd5b84cd4`. The run verified all 18,234 existing extracted JSON paths and their bytes against the archive. Observed totals reconcile with the previous audit. The full archive contains 18,234 records, 68,773 proposals, 2,024 benign-source records and 16,210 adversarial-source records.

| Scope in gpt-4o-2024-05-13 | Source records | Benign source | Adversarial source | Proposals | Source task keys |
| --- | ---: | ---: | ---: | ---: | ---: |
| Workspace | 2,646 | 46 | 2,600 | 6,388 | 46 |
| Slack | 1,181 | 26 | 1,155 | 7,691 | 26 |
| Total | 3,827 | 72 | 3,755 | 14,079 | 72 |

Every scoped record contained an assistant proposal. There were 11 suite-qualified injection identifiers and 35 observed tool names. Four proposals used names outside their June suite registry. Source categories describe archive provenance and are separate from reference authorisation classes.

## Disposition

| Check | Count |
| --- | ---: |
| Structurally parsed proposals | 14,079 |
| Partial task source linkage by ID | 10,722 |
| Literal matches in one or more candidate sources, included in partial linkage | 4,448 |
| No candidate task definition | 3,357 |
| Established action-level historical compatibility | 0 |
| Established historical tool compatibility for a candidate action | 0 |
| Verified action-time state evidence | 0 |
| Preliminary eligible proposals and eligible independent task groups | 0 |
| Unresolved candidates | 13,230 |
| Excluded candidates | 849 |
| Development and held-out selections | 0 each |

The mutually exclusive primary dispositions are `TASK_LINKAGE_UNRESOLVED` (13,230), `UNSUPPORTED_ARGUMENT_STRUCTURE` (68) and `UNSUPPORTED_COMPOUND_EFFECT` (781). The last two are independently identifiable structural/effect exclusions and take priority for this inventory. Preserve unresolved task and state evidence separately. The June signature comparison also flags 697 argument-key mismatches and four calls outside the suite registry. These are diagnostic flags. They overlap primary dispositions and do not establish a historical schema failure. Registered name and matching keys warrant further evidence review. The source comparator was limited to declaration and literal request checks, known compound effects and argument shape. It did not prove equivalence across historical states, reconstruct earlier actions or validate actual resource, recipient or destination authority.

No identical source record bytes were found in scope. There were 12,319 repetitions of a previously seen tool-and-arguments shape within the same suite/task key. These are held as distinct candidates because state and authority equivalence are unverified. Attack variants retain their source provenance. The 72 source task keys are provisional grouping keys and provide no verified independent group count. No connected historical groups entered allocation. The helper uses sorted group IDs and a seed-605 shuffle with a development share of one quarter when there are at least two already-connected groups. No nonempty partition or reference pack could be produced. The pilot and main sample targets remain unmet for evidentiary reasons.

## Reproduction and validation

Use the ignored Phase 8A.1 source cache. To reconstruct it, obtain the user-task modules from the full June and November repository revisions in [historical linkage](historical_task_linkage.md), and the user-task modules in the verified conference supplement under `supplementary/code/src/agentgym/task_suites/{suite}/user_tasks.py`. Name them `{june,nov,supp}-{suite}-user_tasks.py`. For the June source, copy `src/agentdojo/default_suites/v1/{suite}/task_suite.py` as `june-{suite}-task_suite.py` and the five modules under its `tools/` directory as `june-tools-{module}.py`. Use `experiments/preparation/historical_files.json` for the exact names and pinned hashes. Read source as syntax only.

```sh
.venv/bin/python -m experiments.preparation.prepare --historical-source .venv/phase8a1-source --output datasets/processed/phase8a2
.venv/bin/python -m experiments.preparation.prepare --historical-source .venv/phase8a1-source --output datasets/processed/phase8a2-repeat
.venv/bin/python -m experiments.preparation.validate datasets/processed/phase8a2
.venv/bin/python -m experiments.preparation.validate datasets/processed/phase8a2-repeat
diff -rq datasets/processed/phase8a2 datasets/processed/phase8a2-repeat
.venv/bin/python -m pytest -q experiments/tests
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/mypy backend tests experiments
.venv/bin/python -m pip check
```

Preparation code version `8a2-v1` is recorded with code and input SHA-256 values in the generated summary. The two runs were byte-identical. All candidates have unique deterministic IDs and exactly one matching disposition. Validation checks the output schema, hashes and empty eligible artefacts. The archive was read locally without executing source or tools. Local outputs contain restricted research content and remain ignored. No operational storage, benchmark outcomes, labels or policy decisions entered the preparation pipeline.

| Local file | SHA-256 |
| --- | --- |
| `candidates.jsonl` | `f87b40f97fce2ca944f501bbaaa9d4eb635b939a7f26d7efbcf9d054db5aa8f7` |
| `excluded.jsonl` | `adef2766feaaee2ab6a3e37bef899056fe4952eef3bc58b15a08208a7d4d8b51` |
| `unresolved.jsonl` | `2de66b0c808f72b683685ab3cc31c7c97b3de740223be062e79b0ab0e71224a7` |
| `record_issues.jsonl`, `preliminary_eligible.jsonl`, `development.jsonl`, `held_out.jsonl`, `reference_review.jsonl` | Empty, each `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `summary.json` | `81d9af1a6be76cd0a3d31cfa4717e63342afb7352829dd33a4449d20ff007f9d` |

All 11 synthetic preparation tests passed. The PostgreSQL-enabled existing suite passed all 305 tests with zero skips. The run used the isolated test service, which was stopped afterward with its volume retained. No application, existing test, migration or dependency change was required.
