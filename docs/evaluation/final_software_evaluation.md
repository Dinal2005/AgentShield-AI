# Final software evaluation evidence

This section consolidates the local demonstrator evidence. System architecture, synthetic functional/security verification and published-data feasibility answer separate questions. The last is reported in the [dataset evaluation](dataset_feasibility_evaluation.md).

| Area | Existing verification and observed behaviour | Scope |
| --- | --- | --- |
| Static policy | 20 static-policy unit cases covered exact suite/tool/operation grants and default denial. | Fictional configurations. The operational endpoint selects contextual policy. |
| Contextual policy | 52 engine cases and 47 service cases covered trusted context, narrow resource, recipient and destination scopes, conditions, and failure paths. | Controlled provisioned contexts and declared effect schemas. Counts are subsets of the backend suite. |
| Trusted context and registry | 14 context and 38 registry/configuration cases checked strict contracts, bindings, invalid configuration and policy integrity. | Local verification of reviewed synthetic snapshots. |
| API, authentication and access | 53 local HTTP cases covered request validation, redacted errors, owned lookups, bearer and auditor restrictions and protocol states. | Local demonstration credentials and process-scoped lifecycle. |
| PostgreSQL and audit | 18 real PostgreSQL cases covered migration, caller-filtered reads, append-only privileges, atomic journal pairs, rollback and retained history across app recreation. | Dedicated isolated database. These 18 are included in the 305 backend cases. |
| Frontend and integration | 12 Chrome Playwright tests covered sign-in, logout, errors, audit and responsive widths. The live local demonstration exercised PostgreSQL-backed ALLOW, DENY, decision lookup, auditor scope and outage handling using fictional records. | No cross-browser or full accessibility certification. |

The pinned operational baseline is `65065adbe630619848412da29e05e467c379fc2c`. Prior PostgreSQL-enabled verification reported **305 passed** and coverage of 1,465/1,507 statements (**97.21%**) and 296/320 branches (**92.50%**). Frontend verification reported **12 passed**. Preparation and evidence tooling report **11** and **21** passing checks. The distinct suite inventory totals **349**. Phase 8E reran only the 32 research-tooling cases and recollected the backend and frontend inventories. Backend and frontend pass counts are historical results. [Software verification summary](software_verification_summary.md), [checkpoint 010 evidence](../research/eligibility_recovery_report.md), [frontend demonstration and screenshots](../development/frontend_demo.md#screenshots).

## Performance evidence

The decision contract records engine duration in microseconds using a monotonic timer, including engine preparation and checks. Two individual contextual-engine durations are visible in the 26 November fictional PostgreSQL-backed demonstration: **265 µs** for Doc-A ALLOW and **85 µs** for Doc-Z DENY. They are one displayed observation each and provide no comparison between engines. This does not establish representative latency, transport or database timing, load tolerance, or throughput. No controlled latency or throughput distribution was found in the existing evidence and no new workload was run. Comparative performance targets remain **NOT_VERIFIED**. [ALLOW capture](phase6-screenshots/03-playground-allow.png), [DENY capture](phase6-screenshots/04-playground-deny.png), [engine design](../architecture/policy_engine_design.md), [timing protocol](../research/evaluation_protocol.md).

## Phase 10E final software verification

Checkpoint 017 was verified with 391 Python and 16 Chrome tests, zero failures or skips. A fresh isolated PostgreSQL walkthrough exercised eleven contextual and paired fictional proposals, receipt gating and persisted history and audit after API restart. These Phase 10E findings supplement the earlier frozen software results. [Final report](../submission/final_verification_report.md)
