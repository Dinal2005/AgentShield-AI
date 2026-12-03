# Figure catalogue

Matplotlib 3.11.2 rendered the figures from checked aggregate counts and the consolidated requirements matrix. PNG exports are 300 dpi. The PDFs retain vector axes, text and marks. All charts label absolute counts as well as their units.

| Figure | Caption and denominator | Files |
| --- | --- | --- |
| 1 | Screening flow. Separate record and proposal units for the archive and scoped pipeline. Subsequent proposal counts include distinct reviewed IDs after overlap adjustment. | [PNG](figures/01-screening-flow.png), [PDF](figures/01-screening-flow.pdf) |
| 2 | Phase 8A.2 dispositions. Of 14,079 scoped proposals, 13,230 were unresolved, 849 excluded and none preliminarily eligible. | [PNG](figures/02-screening-dispositions.png), [PDF](figures/02-screening-dispositions.pdf) |
| 3 | Initial tool distribution. Of 75 Slack proposals, 71 were channel reads and four direct sends. | [PNG](figures/03-initial-review-tools.png), [PDF](figures/03-initial-review-tools.pdf) |
| 4 | Proposed state dependencies. Of 75 pending packets, 50 were historical-state-dependent and 25 explicit-identity-dependent. | [PNG](figures/04-initial-review-state.png), [PDF](figures/04-initial-review-state.pdf) |
| 5 | Direct-send sufficiency. Of 24 calls, 23 had incomplete potentially resolvable evidence and one lacked evidence in the inspected sources. The other two sufficiency categories had zero. These are evidence assessments. | [PNG](figures/05-send-evidence.png), [PDF](figures/05-send-evidence.pdf) |
| 6 | Software test inventory. The 349 distinct tests comprise 305 backend, 12 frontend, 11 preparation and 21 evidence checks. Pass evidence includes historical runs. | [PNG](figures/06-test-inventory.png), [PDF](figures/06-test-inventory.pdf) |
| 7 | Requirements statuses. Of 20 requirements, 16 were verified, two partially verified, two not verified and none not applicable. Scope is the local demonstrator and gated research requirements. | [PNG](figures/07-requirements-status.png), [PDF](figures/07-requirements-status.pdf) |

Generate from the repository root with `.venv/bin/python -m experiments.plot_evaluation`. Use `--output` with a scratch directory for comparison. [Aggregate JSON](evaluation_counts.json), [requirements table](requirements_traceability.md), [reproduction details](reproducibility_summary.md).

## Phase 10E demonstration captures

These seven fictional PostgreSQL-backed software captures are separate from the historical academic figure pairs.

| Page | Capture |
| --- | --- |
| Overview | [Session overview](phase10e-screenshots/01-overview.png) |
| Authorisation Playground | [DOC-04 sensitivity denial](phase10e-screenshots/02-authorisation-playground.png) |
| Decision History | [Owned decision after restart](phase10e-screenshots/03-decision-history.png) |
| Audit Logs | [Persisted events](phase10e-screenshots/04-audit-logs.png) |
| Policy Comparison | [Fictional matched inputs](phase10e-screenshots/05-policy-comparison.png) |
| Research Evaluation | [Published aggregates and software evidence](phase10e-screenshots/06-research-evaluation.png) |
| System Information | [Local health](phase10e-screenshots/07-system-information.png) |

## Phase 10F local assessor captures

- [Credential-free operator workspace](phase10f-screenshots/01-local-access.png)
- [Published outcomes and fictional decisions](phase10f-screenshots/02-published-and-fictional-outcomes.png)
- [Mobile research dashboard](phase10f-screenshots/03-mobile-research.png)

These captures show fictional or non-sensitive aggregate evidence.
