# Phase 8A.4 eligibility recovery report

Reviewed on 26 November 2026. Supervisor acceptance of the revised method was not in the available record. Phase 8A.2's student-reported clearance remains scoped to the activities recorded there. It does not establish acceptance of this refinement.

The requested checkpoint 010 was absent from the local history. Work proceeded on verified checkpoint 009 (`2d2a51ffa10f35ea3d32ac6e325ebf9c0b08b3ee`) with the nine existing Phase 8A.3 documentation changes preserved. The annotated `v1.0.0-software-baseline` still resolves to `65065adbe630619848412da29e05e467c379fc2c`.

| Measure | Result |
| --- | --- |
| Experimental candidates reviewed under the draft | 0 |
| New experimental dispositions and distributions | None. No candidate tranche was opened or screened. |
| Existing Phase 8A.2 results | 14,079 candidates, 13,230 unresolved, 849 excluded, zero preliminarily eligible and zero allocated research groups. |
| New research outputs | None. Both Phase 8A.2 output directories validated and remained byte-identical. |
| Software pathway | `EvidenceReview` validates a fixed schema. The pure `screen()` function uses completed, source-backed claims and returns a versioned disposition and rationale. It has no archive input or engine calls. |
| Verification | 11 existing preparation tests, 21 new fictional evidence tests and 305 PostgreSQL-enabled backend tests passed. Ruff lint and format, strict mypy and pip check passed. |

Both archives retain SHA-256 `c607d4f4337aba534af50a4b289fd499cb4f3cfd6357c88be802956dd5b84cd4`. The Phase 8A.2 summary remains `81d9af1a6be76cd0a3d31cfa4717e63342afb7352829dd33a4449d20ff007f9d`. Output reproducibility here means verified preserved manifests and byte equality. No new research preparation run was performed. Fictional screening output serialisation was deterministic.

To reproduce software verification from the repository root:

```sh
.venv/bin/python -m pytest -q experiments/tests/test_preparation.py experiments/tests/test_screening.py
.venv/bin/ruff check .
.venv/bin/ruff format --check .
.venv/bin/mypy backend tests experiments
.venv/bin/python -m pip check
.venv/bin/python -m experiments.preparation.validate datasets/processed/phase8a2
.venv/bin/python -m experiments.preparation.validate datasets/processed/phase8a2-repeat
diff -rq datasets/processed/phase8a2 datasets/processed/phase8a2-repeat
```

Backend regression used the separate PostgreSQL test service with `AGENTSHIELD_RUN_POSTGRES_TESTS=1 .venv/bin/python -m pytest -q tests`. It was stopped afterward. Operational code, tests, migration and lock files were unchanged. No benchmark, recorded tool, policy engine or external LLM was run on records.

Recommend supervisor review of the draft and explicit authorisation of a time-boxed tranche before real screening. Historical equivalence, full effect representation and relevant state still need reviewed evidence. A direct-effect frame may systematically omit more complex and ambiguous actions. If eligibility remains insufficient, seek approval for the compatibility-study fallback. See the [draft evidence gates](refined_eligibility_protocol.md) and [recovery options](research_feasibility_assessment.md).
