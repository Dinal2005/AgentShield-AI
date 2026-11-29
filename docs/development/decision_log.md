# Development decision log

| ID | Date | Decision | Rationale |
| --- | --- | --- | --- |
| D-001 | 25 November 2026 | Preserve the existing Git history and .gitattributes. | The initial commit already establishes version control. |
| D-002 | 25 November 2026 | Limit Phase 1 to the repository scaffold and planning documentation. | Implementation and evaluation are later phases. |
| D-003 | 25 November 2026 | Record AgentDojo at the publication level and defer record selection. | Artifact eligibility and permitted use depend on the detailed ethics methodology. |
| D-004 | 25 November 2026 | Ignore raw and processed data by directory and retain empty folder markers in Git. | Keep local research artifacts outside version control. |
| D-005 | 25 November 2026 | Use Homebrew Python 3.11.18 and a Git-ignored project .venv. | Use the required Python version with isolated packages. |
| D-006 | 25 November 2026 | Declare core, research and development dependencies in pyproject.toml and freeze the resolved macOS arm64 environment in requirements.lock. Use the Psycopg binary extra. | Record exact dependency versions and import the driver using its bundled client libraries. |
| D-007 | 25 November 2026 | Share portable VS Code settings while ignoring other workspace-local editor files. | Standardise interpreter selection, testing and Ruff settings across checkouts. |
| D-008 | 25 November 2026 | Propose the foundation Git checkpoint for approval. | The 32 project files were reviewed before the source audit. The index remained untouched. |
| D-009 | 25 November 2026 | Pause automatic acquisition at the Drive confirmation and retain the author-linked ZIP as the intended source. | The official Zenodo item is a software deposit with its own version and integrity metadata. |
| D-010 | 25 November 2026 | Use v0.1.35 only as a pinned source-code schema reference. | The released conversation archive still requires direct schema verification. |
| D-011 | 25 November 2026 | Extract only the JSON members after ZIP preflight and retain the untouched original. | AppleDouble sidecars are archival metadata outside the structural audit and include executable flags. |
| D-012 | 25 November 2026 | Ignore the pre-existing root runs.zip duplicate and keep the canonical original under datasets/raw. | Both identical archives are excluded from normal Git staging. |
| D-013 | 25 November 2026 | Treat exact literal request matches as partial linkage evidence. | The archive lacks version metadata and includes user IDs absent from inspected historical sources. |
| D-014 | 25 November 2026 | Propose Workspace and Slack with one provisional pipeline and task-group separation. | The archive provides structural coverage, while historical semantics and independent judgement remain pending. |
| D-015 | 25 November 2026 | Propose a fixed suite-level tool-operation allowlist and an independent reference protocol. | Both policies receive identical proposals and the held-out decisions remain isolated from tuning. |
| D-016 | 25 November 2026 | Defer Banking and Travel to optional extensions. | Initial scope depends on historical linkage and decision evidence in Workspace and Slack. |
| D-017 | 25 November 2026 | Propose paired task-group resampling when independent groups support it. | Action-level independent tests would ignore within-task correlation. |
| D-018 | 25 November 2026 | Propose a modular monolith and an independently testable domain. | Reduce deployment complexity while retaining isolation for policy and research work. |
| D-019 | 25 November 2026 | Journal runtime decisions and audit events atomically, and keep research references offline. | Prevent unaudited approvals and label leakage. |
| D-020 | 25 November 2026 | Separate decoded proposal input from registry-canonicalised ToolProposal. | Only the registry derives an operation and binds it to a frozen schema revision. |
| D-021 | 25 November 2026 | Use bounded flat arguments, exact namespaced scopes and strict checked JSON publishing. | Limit input ambiguity and establish deterministic snapshots without implementing policy rules. |
| D-022 | 25 November 2026 | Bind and revalidate static configuration at engine construction. | Prevent unchecked model copies and mismatched registry snapshots from being used in decisions. |
| D-023 | 25 November 2026 | Record preparation-plus-evaluation duration in the static decision. | Keep current decision timing distinct from later policy-only and API measurements. |
| D-024 | 25 November 2026 | Share permission and decision construction across both engines. | Context checks can only narrow a baseline grant and both engines share preparation and timing boundaries. |
| D-025 | 25 November 2026 | Require separate bound context evidence and an explicit reviewed effect map. | Fail closed on missing facts and effects while retaining legacy static behaviour. |
| D-026 | 26 November 2026 | Enforce the typed context boundary and directly revalidate configuration instances. | Prevent implicit mapping acceptance and reject undeclared unchecked configuration fields before decisions. |
| D-027 | 26 November 2026 | Use controlled local identity and contextual policy providers with no static fallback. | Preserve separation between the operational service and research comparison. |
| D-028 | 26 November 2026 | Lease the current context through mandatory journalling and make local revocation terminal. | Keep the local decision and revision consistent without durable infrastructure. |
| D-029 | 26 November 2026 | Use a locally provisioned hash-only bearer adapter and server-selected contextual policy. | Keep HTTP identity and operational permissions separate from proposal input. |
| D-030 | 26 November 2026 | Decode bounded streams once and scope history to the authenticated principal. | Reject ambiguous JSON and prevent cross-principal record access. |
| D-031 | 26 November 2026 | Use explicit PostgreSQL mode with Alembic migrations, a restricted runtime role and atomic journalling. | Preserve fail-closed service behaviour without replacing the verified in-memory testing mode. |
| D-032 | 26 November 2026 | Use actor-filtered audit sequence keysets and retain process-local context lifecycle. | Preserve stable retrieval during inserts while deferring durable revocation and identity coordination. |

## 26 November 2026 — Phase 6 dashboard boundaries

- Use React, Vite, TypeScript, responsive CSS and small hash navigation for seven stable views. Native forms and tables keep the interaction model familiar.
- Verify credentials via live tool metadata and scope protected state to an in-memory session. Route protection in the browser complements independent authorisation on every backend request.
- Summarise only the 50 most recent unique decisions returned for this session's submissions. Retrieve history by UUID and enrich audit events through the same principal-scoped API.
- Keep policy comparison educational and reserve the research page for future approved evidence. Use the existing backend-selected context-aware policy for the playground.

## 26 November 2026 — Phase 7 release review

Recommend checkpoint 006 as the local software demonstrator freeze baseline. Hold any research configuration freeze until ethics, historical linkage, independent review, pilot feasibility and paired evaluation protocols receive separate approval. The [software evidence](../evaluation/software_verification_summary.md) records the verification basis.

## 26 November 2026 — Phase 8A.1 research decisions

Retain Workspace and Slack under one provisional pipeline until linkage and effect review can justify the frame. Require exact or decision-relevant invariant source evidence, preserve compound effects during compatibility review and separate context construction from independent reference review. Freeze shared permissions using development-only evidence before any held-out execution. See the [approval gates](../research/research_approval_gates.md).

## 26 November 2026 — Phase 8A.2 screening decision

Preserve every scoped proposal in a restricted comparison inventory. Treat source ID and request matches as partial evidence until the historical effects, task scope and action-time state are supported. Keep research partitions and reviewer materials empty while preliminary eligibility is empty. See the [preparation report](../research/dataset_preparation.md).

## 26 November 2026 — Phase 8A.3 recovery decision

Recommend seeking approval for a narrow direct-effect evidence review with a separately approved compatibility-study fallback. Preserve the Phase 8A.2 zero-eligibility result and keep the proposed criterion unapplied until reviewed. See the [recovery assessment](../research/research_feasibility_assessment.md).

## 26 November 2026 — Phase 8A.4 draft evidence gate

Keep the eligibility screen independent of archives and operational policies until the refined methodology is approved. Preserve the zero-eligibility inventory and require accountable evidence review before integrating a positive path with experimental data. See the [draft protocol](../research/refined_eligibility_protocol.md).

## 29 November 2026 — Phase 8A.5 feasibility decision

Keep all eligibility packets pending for accountable review. Retain the approved research question and the original Phase 8A.2 result. Defer sampling and annotation until a defensible eligible frame is verified. See the [feasibility decision](../research/eligibility_feasibility_results.md).

## 29 November 2026 — Phase 8E

Pause further eligibility recovery unless genuinely new evidence warrants review. Prepare a provisional feasibility-focused academic evaluation. Preserve the original title, comparative question and approval record until the supervisor accepts any revision. See the [evidence pack](../research/dissertation_evidence_pack.md).
