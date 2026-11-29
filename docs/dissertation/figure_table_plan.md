# Proposed figure and table placement

Review the [seven exported academic figures](../evaluation/figure_catalogue.md). Use the smallest set that advances the argument. The PNGs and vector PDFs exist and were reviewed in Phase 8E. Use vector when accepted by the submission workflow. Keep their original denominators.

| Number | Visual and source | Placement | Purpose and interpretation |
| --- | --- | --- | --- |
| Figure 1 | Gateway component and trust boundary view from [UML §§2 and 9](../architecture/uml_diagrams.md) | Ch. 4 | Explain where untrusted proposals cross into authentication, policy and the journal. Create one student-checked render or use the prose flow if rendering remains unverified. |
| Figure 2 | [Dataset preparation and screening flow](../evaluation/figures/01-screening-flow.pdf) | Ch. 3, refer back in Ch. 6 | Keep records and proposals in separate panels, then explain the 95 reviewed distinct IDs and zero verified eligible. |
| Figure 3 | [Single local DENY screenshot](../evaluation/phase6-screenshots/04-playground-deny.png), if needed | Ch. 5 | Illustrate reason and scope using a fictional example. Omit if the decision-flow excerpt is sufficient. |
| Table 1 | [Static vs contextual architecture](../evaluation/architectural_comparison.md) | Ch. 4 | Compare baseline inputs, scope and control-path differences. |
| Table 2 | [Software results and requirement statuses](../evaluation/final_software_evaluation.md), [matrix](../evaluation/requirements_traceability.md) | Ch. 6 | Distinguish historical runs, Phase 8E reruns, coverage and unverified research criteria. |
| Table 3 | [Feasibility and overlap](../evaluation/dataset_feasibility_evaluation.md) | Ch. 6 | Explain reasons and deduplication. Include only numbers needed alongside Figure 2. |
| Table 4 | [Project plan and actual milestones](../../PROJECT_STATUS.md), [development chronology](../development/development_log.md) | Ch. 4 | Show initial milestones and actual adaptations without rewriting dates. |

## Supporting seven-figure mapping

| Existing figure | Proposed location | What the reader should take from it |
| --- | --- | --- |
| 01 Screening flow | Main Figure 2 | Record and proposal counts are distinct. |
| 02 Initial dispositions | Appendix F, Figure F1 | 13,230 unresolved and 849 excluded out of 14,079. Initial/preliminary eligibility remained zero. |
| 03 Initial review tools | Appendix F, Figure F2 | The 75-packet tranche contains 71 reads and four sends. |
| 04 Proposed state dependencies | Appendix F, Figure F3 | Proposed classification of 50 historical-state and 25 explicit-identity cases. |
| 05 Direct-send sufficiency | Appendix F, Figure F4 | Of 24 assessed, 23 incomplete and one unavailable. Assessment categories do not indicate reference outcomes. |
| 06 Test inventory | Appendix E, Figure E1 | 349 distinct tests across suites. A chart of inventory does not establish methodology or attack performance. |
| 07 Requirements status | Appendix B, Figure B1 | 16 verified, two partially verified and two not verified out of 20. |

Architecture Mermaid sources were manually reconciled. The evidence record does not establish visual or parser validation. For Appendix C, prioritise sequence (§5), policy flows (§§6–7), transactional ER (§8), trust boundary (§9), and deployment (§10). §11 describes the proposed offline workflow, pending. Use the verified preparation flow for work actually performed. Spot-check any student-rendered diagram against service leases, PostgreSQL journal commit and no execution path before inclusion. [Architecture diagrams](../architecture/uml_diagrams.md), [software verification](../evaluation/software_verification_summary.md).
