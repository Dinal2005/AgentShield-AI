# Artefact inventory

| Include in the proposed assessor copy | Location |
| --- | --- |
| API, domain, policy, registry, service and persistence source, including versioned fixtures | [Backend](../../backend/) |
| Dashboard source, configuration and Chrome tests | [Frontend](../../frontend/) |
| Python and frontend manifests and resolved dependency locks | [pyproject.toml](../../pyproject.toml), [requirements.lock](../../requirements.lock), [package.json](../../frontend/package.json), [package-lock.json](../../frontend/package-lock.json) |
| Local configuration template, Compose and Alembic definitions | [.env.example](../../.env.example), [compose.yaml](../../compose.yaml), [alembic.ini](../../alembic.ini), [migrations](../../migrations/) |
| Backend and research preparation tests | [Backend tests](../../tests/), [preparation tests](../../experiments/tests/) |
| Architecture and requirements | [Architecture](../architecture/), [requirements traceability](../evaluation/requirements_traceability.md) |
| Reproduction and execution | [README](../../README.md), [setup guide](artefact_setup_guide.md), [demo checklist](demonstration_checklist.md) |
| Selected fictional screenshots, aggregate counts and evaluation figures | [Evaluation evidence index](../evaluation/evaluation_evidence_index.md), [demo screenshot selection](demonstration_checklist.md#screenshot-selection) |
| Reusable offline source, provenance and reproduction notes | [Preparation source](../../experiments/preparation/), [plotting source](../../experiments/plot_evaluation.py), [dataset preparation](../research/dataset_preparation.md), [source cache reproduction](../research/source_cache_reproduction.md) |

Exclude virtual environments, dependency and build directories, caches, coverage output, Playwright traces, local configuration and credentials, local databases/volumes/dumps, confidential coursework and ethics materials, and temporary files. Exclude both `runs.zip` copies, extracted conversations, processed case material and local source caches. Use the tracked tree as a starting point for a reviewed file inventory.

The AgentDojo supplement identifies code and data as MIT, with notice required when distributing copies or substantial portions. The ZIP contains no standalone notice and permissions for embedded third-party material remain unverified. Cite the author release and document acquisition separately. The operational demonstration and synthetic tests require no archive redistribution. [Dataset provenance](../research/dataset_provenance.md).

The brief asks for a copy of the artefact, supporting files such as README/setup/user instructions, and a repository link or ZIP via Aula where applicable. The evidence above supports independent assessment. Confirm delivery format and assessor access before assembling the submission. [Readiness checklist](submission_readiness.md).

## Proposed final manifest additions

Include the [software snapshot](../evaluation/software_verification_snapshot.json), Phase 10E screenshots, the final verification and limitations documents, and the [proposal alignment map](proposal_alignment.md). Retain the aggregate evidence JSON under `docs/evaluation/` because the dashboard imports it. Exclude IDE-specific settings such as `.vscode/` from the assessor copy, even if some settings are tracked locally. The archive and source cache remain external acquisitions. Final packaging awaits format and access confirmation.

Retain both Phase 10F aggregate JSON files and their reproduction scripts, [archive_outcomes.py](../../experiments/archive_outcomes.py) and [fictional_outcomes.py](../../experiments/fictional_outcomes.py). Include the [local assessor captures](../evaluation/figure_catalogue.md#phase-10f-local-assessor-captures) and documentation of both runtime profiles.
