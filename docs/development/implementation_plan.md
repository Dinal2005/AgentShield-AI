# Accelerated implementation plan

Proposed sequence after Phase 3B approval. Estimates are focused working days and exclude approval delays. The submission deadline was not provided in this brief. Reconcile these estimates with the academic schedule before committing to dates. The original milestone table remains in [project status](../../PROJECT_STATUS.md).

| Stage | Deliverable and dependencies | Acceptance and planned tests | Risk | Effort |
| --- | --- | --- | --- | --- |
| 1 | Domain contracts and strict validation after design approval | Canonical proposals and boundary cases, T-01 | Schema drift | 1–2 days |
| 2 | Versioned registry and frozen rules after stage 1 | Rule references validated, T-02, T-07 | Historical tool uncertainty | 1–2 days |
| 3 | Static engine after stage 2 | Deterministic exact checks, T-02 | Baseline unfairness | 1 day |
| 4 | Context-aware engine after stages 2–3 | Bound context, scopes and fail-closed results, T-03 | Unresolved context and identities | 2–3 days |
| 5 | Safe decision explanations after stages 3–4 | Stable reason contract, T-04 | Sensitive explanation text | 1 day |
| 6 | Consolidated unit verification alongside stages 1–5 | Validation and policy regression suite, T-01–T-04 | Missed edge cases | 1–2 days |
| 7 | FastAPI integration after unit verification | Authenticated API contract, T-05 | Identity configuration | 2 days |
| 8 | PostgreSQL and audit after domain and API contracts stabilise | Constraints, roles and atomicity, T-06 | Retention and migration design | 2–3 days |
| 9 | Offline harness after policy freeze and separate research approval | Paired inputs and isolated references, T-07–T-08 | Ethics, linkage and eligibility | 3–5 days for harness only |
| 10 | Optional dashboard after API stable | Accessible views and empty research results, T-09 | Schedule creep | 2–4 days |
| 11 | Final integration and documentation after core stages | Repeatable end-to-end synthetic verification and release notes, T-05–T-10 as applicable | Insufficient review time | 2 days |

Prioritise stages 1–8 and 11 for a working local demonstrator. Omit the optional dashboard if schedule is tight. Research preparation, reviewer availability and actual measurements require separate planning and approval.
