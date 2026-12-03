# Reproducibility summary

| Asset | Verified reference and reproduction route |
| --- | --- |
| Operational baseline | Local annotated tag `v1.0.0-software-baseline` resolves to `65065adbe630619848412da29e05e467c379fc2c`. |
| Evaluation workspace | Checkpoint 011 `a754258e10d74dbd5d9ea4e4b6935a353fb2d37d` was HEAD at consolidation. Checkpoint 012 was absent locally. Pending Phase 8A.6 documents were preserved. |
| Dependencies | Python 3.11.18 and pip 26.2.2 with [requirements.lock](../../requirements.lock). Node 24.21.0 and npm 11.19.0 with [frontend lock](../../frontend/package-lock.json) and Chrome. See the [recorded setup](software_verification_summary.md). |
| Database | Pinned PostgreSQL 16.15 image in [Compose](../../compose.yaml), migration `0001_operational_journal`, loopback demo and separate test database. Follow the [database startup and migration guide](../../README.md#phase-5b-local-postgresql-mode). |
| Records | Obtain the author-linked ZIP according to [provenance](../research/dataset_provenance.md). Keep both copies and the existing verified raw extraction ignored. Both copies retain SHA-256 `c607d4f4337aba534af50a4b289fd499cb4f3cfd6357c88be802956dd5b84cd4`. |
| Historical source | Restore the checked June and November commits, July v0.1.9 and supplement using [cache instructions](../research/source_cache_reproduction.md). |
| Research programs | Use the [preparation workflow](../research/dataset_preparation.md#reproduction-and-validation) and [tracked bounded review runner](../research/eligibility_feasibility_results.md#checkpoint-011-reproduction). Use fresh ignored output directories and respect existing approval scope. |
| Tests and figures | See the commands below and [figure catalogue](figure_catalogue.md). |

```sh
.venv/bin/python -m pytest -q experiments/tests/test_preparation.py experiments/tests/test_screening.py
.venv/bin/python -m pytest --collect-only -q tests
npm --prefix frontend test -- --list
.venv/bin/python -m experiments.plot_evaluation
```

To recreate historical backend and browser pass results use the isolated PostgreSQL and installed Chrome instructions in the [verification record](software_verification_summary.md). Phase 8E enumerated both suites, reran 32 research-tooling tests and regenerated the figures. It did not repeat a complete clean checkout, full benchmark reproduction, or human evidence review. Ignored raw/processed data, source cache and local Phase 8A.6 assessments require verified restoration. Charts reproduce from the checked aggregate JSON and requirements table without access to case data. The tracked bounded runner previously reproduced the approved tranche. The targeted Phase 8A.6 assessment remains a local review artifact rather than a fresh-checkout automated workflow.

## Phase 10E independent setup rehearsal

A new Python environment accepted the wheel-only lock. npm ci installed the frontend lock. A separate Compose database on loopback port 55434 was migrated and enterprise-provisioned twice before the real PostgreSQL browser run. The integration database on port 55433 exercised the additive upgrade. Both isolated services were stopped with volumes retained. The legacy demo remained available. [Assessor setup](../submission/artefact_setup_guide.md)
