# Phase 4D security verification

Review and verification date 26 November 2026. Scope covers the complete Python backend, including domain contracts, JSON configuration, proposal canonicalisation, registry and effect mapping, shared baseline, both engines, decision construction, exception handling and timing. Verification uses fictional software inputs. No service, persistence or research evaluation was performed.

## Findings and remediation

| ID | Status and severity | Component, original behaviour and evidence | Impact and prerequisites | Remediation and verification |
| --- | --- | --- | --- | --- |
| SEC-001 | Confirmed, fixed. Medium defence-in-depth concern. | The context entry point passed its argument directly to Pydantic, whose model validator accepts mappings as well as typed instances. The annotation alone did not enforce the separate input contract. | An in-process integration would have to pass a mapping into the controlled context parameter. Structural acceptance could obscure the distinction between decoded input and provisioned evidence. No public connector exists at this phase. | Require a TrustedContextInput instance before nested validation. The regression checks that plain input is rejected before reaching the validator. |
| SEC-002 | Confirmed, fixed. Low configuration-integrity concern. | Engine construction validated serialized snapshots. Pydantic serialization omitted undeclared attributes on unchecked copies before extra-field validation could inspect them. | An internal caller has to use an unchecked helper. Malformed configuration could be accepted by omission. The review did not establish an expansion of a permission. | Strict instance revalidation checks nested fields directly and produces detached validated configuration. Regressions cover unknown fields and independently bound immutable snapshots. |

## Trust boundaries and defensive behaviour

The proposal supplies opaque task and suite identifiers and bounded decoded arguments. Registry lookup derives canonical tool and operation semantics. Only controlled configuration determines baseline grants and reviewed effect completeness. Context, expected binding and facts arrive separately. Matching context ID, revision, task, principal, suite and purpose establishes consistency. It cannot authenticate a principal or verify the evidence publisher. Benchmark results, annotations and research labels do not enter either policy interface.

Exact ASCII identifiers are case-sensitive and namespaced. Invalid values including whitespace, Unicode variants, control characters and excess length fail proposal or argument validation. Valid but out-of-scope identities yield a scope denial. The tests cover copied proposal arrays, immutable scopes, detached configuration snapshots and stable digests. Registry revision, digest and rule mismatches fail construction. Hashes bind canonical representations to expected values. They supply no signature or authenticity guarantee.

A complete effect declaration must cover each identity argument. Missing completeness denies, while a reviewed empty group represents no effect in that category. Every affected resource, recipient and destination must match an exact grant. Repeated arguments within one effect group are rejected at configuration, and effect groups remain independently checked. Mapping accuracy and effects outside the declared schema require independent review. Condition facts must be strict booleans and a required fact must have only true observations. Missing, false, conflicting or unsupported evidence denies. Body text confers no authority.

Bound context must pass active-state, identity, provenance and validity checks. The UTC interval includes valid_from and excludes expires_at. The result is time-specific and does not establish revocation or state at downstream use. Fixed explanation templates omit raw input. Malformed proposals raise typed errors, well-formed unsupported tools receive a denial, invalid configuration fails construction and unexpected failures propagate without a decision. Future API handlers must avoid emitting input values, raw validation details, stack traces and internal digests. Future audit persistence must enforce redaction and access control.

## Invariant verification

| Invariant | Observed synthetic evidence |
| --- | --- |
| Baseline preservation and fairness | Paired checks share validation, lookup, operation derivation and baseline grants. Context cannot override baseline denial. Static evaluation receives no task scope. |
| Permission monotonicity | Removing operation, resource, recipient or destination grants from the fixture changes ALLOW to DENY. |
| Scope confinement | One unapproved identity denies a proposal with multiple affected resources, recipients or destinations. |
| Task and temporal confinement | Mismatched task/binding, absent binding, inactive binding, future context and exact expiry deny. Fixed UTC time keeps boundary assertions deterministic. |
| Determinism | Identical fixed inputs yielded the same outcomes, reasons and proposal digests. Metadata such as decision IDs can vary. |
| Failure safety | Malformed inputs, malformed snapshots and injected internal failures produced typed errors or safe denials. |
| No tool execution | Import and call-path review found no execution adapter. Network connection sentinels remained untouched during paired evaluation. |

These observations are finite software verification evidence. They do not establish formal proof or AgentDojo effectiveness.

## Open integration and residual risks

| ID | Risk and owner |
| --- | --- |
| SEC-003 | Open integration risk. The future API must reject duplicate JSON object members before conversion to dictionaries. The configuration loader already rejects duplicates in its raw input. The decoded proposal validator cannot recover members lost earlier. |
| SEC-004 | Open service responsibility. Authenticate callers, enforce lookup authority, verify current context revision and provenance, and establish fact authority, freshness and revocation. Phase 4E must keep untrusted input out of the separately supplied evidence channel. |
| SEC-005 | Open configuration and semantics risk. Restrict registry and policy publishers and use a trusted digest reference. Independently verify effect completeness and canonical namespaces before historical use. |
| SEC-006 | Residual risk. Context or environment state may change between decision and use. A future enforcement integration needs to bind the exact decision to its action and recheck freshness where required. |
| SEC-007 | Open adapter responsibility. Map typed failures to redacted API responses, keep research evidence and internal digests out of response payloads, and verify audit retention and confidentiality separately. |

## Verification and coverage

Both pytest runs collected **181** cases, including **157 existing** and **24 new** checks. All passed, with **zero failures and zero skips**. Statement coverage was **539/544 (99.08%)**, and branch coverage was **122/126 (96.83%)**. Ruff lint and formatting, strict mypy on backend and tests, pip check and the dependency-lock comparison passed.

The defensive operation-mismatch fallback cannot be reached through the validated single-operation registry. Configuration rejects incompatible rule pairs. Missing or malformed mapped identities are rejected by the normal schema and registry path. The resolver's defensive failure and resulting denial remain in place for inconsistent internal state. The closed argument-kind enum has an unreachable fall-through. Tests exercise supported inputs without bypassing production validation or changing coverage exclusions.

## Phase 4E follow-up on 26 November 2026

All 181 prior cases passed, including SEC-001 and SEC-002 regressions. An additional 47 synthetic cases verified local caller and suite isolation, no caller-selected policy, exact current revisions, terminal revocation, fixed-clock fact freshness, mandatory journalling and fail-closed adapter behaviour. The local context lease serialises revocation and journal commitment within one process. SEC-004 is partially addressed by the controlled local adapters. Production authentication, fact authority and revocation across processes remain open. SEC-003 and SEC-005–007 still require adapter, provisioning or deployment work. See the [service design](../architecture/authorisation_service.md).

## Phase 5A follow-up on 26 November 2026

SEC-003 is addressed at the operational POST boundary by a single bounded JSON decode that rejects duplicate keys at all object levels and rejects non-finite numeric values. SEC-004 and SEC-007 have local HTTP coverage. Authentication is a controlled demonstration adapter and journalling remains volatile. Production resolution and persistence are open.

| ID | Finding during integration | Remediation and verification |
| --- | --- | --- |
| SEC-008 | Initial authentication preceded streamed body receipt, leaving the grant unchecked if revoked while the body arrived. | Recheck the credential grant before invoking the service. The streamed-body regression revokes during receipt and verifies a 401 with no journal entry. A race after the final check remains an integration risk. |
| SEC-009 | Adding HTTP authorisation creates an unbounded growth risk for a journal that previously had no capacity limit. | Bound the demonstration journal to 10,000 entries. On capacity exhaustion, mandatory append fails and HTTP returns 503 instead of a decision. The regression uses a one-entry journal. |

All 281 tests passed including the prior regressions. Coverage was 1206/1230 statements (98.05%) and 253/270 branches (93.70%). Uncovered paths include malformed credential digest provisioning behind settings validation, alternate framing and UUID rejection branches, unexpected parser structure and cursor consistency guards, and earlier defensive engine branches. The Uvicorn launcher was separately executed and shut down on loopback outside pytest coverage. No research effectiveness or latency finding is reported.

## Phase 5B follow-up on 26 November 2026

The dedicated PostgreSQL 16 test suite verified empty upgrade, disposable downgrade/re-upgrade, metadata drift check, owner-filtered reads, append-only runtime privileges, foreign key and duplicate rejection, a real deferred commit failure and bounded advisory-lock waiting. Both real failure paths prevented an authorisation response. The application failed closed for a closed port, invalid database authentication and an incorrect migration. No new confirmed policy bypass was identified. A database may still commit durably if the acknowledgement is lost. PostgreSQL mode has no automatic retry or memory fallback.

All 305 database-enabled cases passed, including previous security regressions. Coverage was 1465/1507 statements and 296/320 branches. Uncovered paths include rare or defensive API framing and cursor guards, catalogue rejection branches, provisioning error/first-role paths in the reused test cluster and existing defensive engine branches. The real Uvicorn startup and provisioning commands were also executed separately. This is software verification.

## Phase 7 review on 26 November 2026

The local defensive regression suite passed against checkpoint 006. The HTTP boundary enforces credential and suite resolution, strict proposal validation and bounded streaming, duplicate-member and depth checks, and redacted error mapping. The service resolves one controlled contextual policy and the current caller/task/suite revision, checks fact freshness, preserves shared baseline checks and requires journal success. Repository queries bind owner and decision ID or owner and audit sequence. Auditor capability and cursor integrity are enforced. Browser review covered in-memory credentials, protected session cleanup and restricted principal reads. The release has no tool dispatcher. No new confirmed defect requiring local remediation was identified.

| Finding | Phase 7 disposition |
| --- | --- |
| SEC-001 | Fixed and regression verified. Trusted evidence requires the typed input channel. |
| SEC-002 | Fixed and regression verified. Nested snapshot validation stays strict. |
| SEC-003 | Fixed at the HTTP boundary and regression verified. |
| SEC-004 | Verified for local credential, task, current revision, revocation and fact authority. Durable cross-process authority remains deferred. |
| SEC-005 | Version, compatibility and digest checks verified. Historical effect completeness and trustworthy publication still require approval. |
| SEC-006 | Residual decision-to-use gap. The system authorises proposals and does not consume decisions to execute actions. |
| SEC-007 | Local redaction and restricted append/read verified. Retention policy and production confidentiality remain open. |
| SEC-008 | During-body revalidation regression verified. A race after the last credential grant check remains. |
| SEC-009 | Volatile journal capacity regression verified. PostgreSQL deployment retention and storage exhaustion remain operational constraints. |

### Accepted local limitations and consequences

| Limitation | Consequence |
| --- | --- |
| Local bearer authentication and HTTP without production TLS | A valid bearer can be replayed while provisioned. A trusted local host and browser are assumed. Shared-host or public threat models are outside this evidence. |
| Process-local identity, current context revision, revocation and trusted facts | SQL snapshots load at startup. Runtime lifecycle decisions are local, can diverge across processes and have no durable mutation contract. Fixed research snapshots cannot validate distributed authority. |
| Credential race after final check and decision-to-use freshness | A credential can change after verification. A context can change after a committed decision. Results represent authorisation at the evaluation instant. |
| Ambiguous database commit acknowledgement and non-idempotent retries | A 503 can coexist with a committed pair. Blind retry can create another decision. A specific known identifier can be reconciled via authorised lookup. |
| Browser cancellation and sign-out | Local data and requests clear, while an accepted write can finish on the server. Application sign-out has no server-side revocation effect. |
| Schema owner and database administrator privileges | Database administrators can change records. Append-only enforcement applies to the restricted runtime role. |
| Distributed rate limiting and production hardening are absent | Verification does not establish availability under hostile load or production infrastructure guarantees. |
| Tool execution is absent | Offline predictions cannot establish prevented downstream side effects, end-to-end agent security or benchmark attack success rates. |

See the [software verification summary](software_verification_summary.md) for commands, coverage and live evidence.

## Phase 10C enterprise comparison

Checkpoint 014 was the implementation baseline. The isolated PostgreSQL-enabled run passed 367 tests with zero failures or skips, including 335 backend tests, 22 of which required PostgreSQL, and 32 offline tooling tests. Backend coverage was 97.27% of statements and 92.27% of branches. One Starlette TestClient deprecation warning was reported. Fourteen Playwright browser regressions passed, including stale response suppression and catalogue errors.

The comparison tests checked both feature flags, auditor capability, enterprise entitlement, revocation, unknown fixtures and rejection of caller-supplied task, recipient, engine and permission fields. Both evaluated engines must match the canonical proposal digest and configured baseline grants. Memory and PostgreSQL tests verified that comparison adds no operational journal records. The existing endpoint stays contextual and continues to journal actual decisions. The database schema was unchanged.

An isolated live Chrome session used a real API with memory storage, exercised all nine scenario outcomes in the playground and comparison, and checked operator denial. PostgreSQL persistence was tested separately. Captures show fictional fixtures and individual software decisions.

| View | Capture |
| --- | --- |
| Desktop legitimate proposal | [ALLOW](phase10c-screenshots/01-desktop-allowed.png) |
| Desktop recipient substitution | [DENY](phase10c-screenshots/02-desktop-recipient-denied.png) |
| Desktop comparison | [Side by side](phase10c-screenshots/03-desktop-comparison.png) |
| Tablet comparison | [768 px](phase10c-screenshots/04-tablet-comparison.png) |
| Mobile playground | [375 px](phase10c-screenshots/05-mobile-playground.png) |

## Phase 10D simulated execution and evidence dashboard

The Phase 10D working tree based on checkpoint 015 passed 381 Python tests with zero failures or skips. This includes 349 backend tests, 22 of which exercised PostgreSQL, and 32 offline tooling tests. Backend statement coverage was 97.27% and branch coverage was 92.06%. Fifteen Chrome Playwright tests passed. Ruff lint and format, strict mypy, pip check, TypeScript, Oxlint, Vite build and Git whitespace checks passed. npm audit reported zero vulnerabilities. Starlette emitted one TestClient deprecation warning.

Tests verified READ and SEND receipts, bound single-use continuations, rejected proposal substitution and static authority, disabled simulation, denied proposals, authentication and validation rejections, post-authorisation simulator failure, and the absence of a receipt on failed PostgreSQL acknowledgement. Comparison remains outside the journal and simulation. Separate controlled sharing fixtures exercise destination scope and fresh, missing, false and expired review observations.

The isolated memory-backed Chrome walkthrough reproduced the nine enterprise cases, the independent comparisons, operator denial, fictional receipts and the aggregate dashboard at desktop, tablet and mobile widths. Captures contain fictional or aggregate data.

- [Desktop READ receipt](phase10d-screenshots/01-desktop-allowed.png)
- [Desktop denied recipient](phase10d-screenshots/02-desktop-recipient-denied.png)
- [Desktop comparison](phase10d-screenshots/03-desktop-comparison.png)
- [Tablet comparison](phase10d-screenshots/04-tablet-comparison.png)
- [Mobile playground](phase10d-screenshots/05-mobile-playground.png)
- [Desktop SEND receipt](phase10d-screenshots/06-desktop-send-receipt.png)
- [Research evidence dashboard](phase10d-screenshots/07-desktop-research-evidence.png)

## Phase 10D.1 resource sensitivity

The Phase 10D.1 working tree based on checkpoint 016 passed 391 Python tests with zero failures or skips. This includes 359 backend tests, 23 of which used PostgreSQL, and 32 offline tooling tests. All 16 Playwright tests passed. Backend statement coverage was 97.14% and branch coverage was 91.42%. Ruff lint and format, strict mypy, pip check, TypeScript, Oxlint, Vite build and Git whitespace checks passed. npm audit reported zero vulnerabilities. Starlette emitted one TestClient deprecation warning.

Tests exercised the DOC-04 outcomes, exact scope, missing classification, namespace matching, multiple resource effects, unsupported levels, version and digest mismatches, caller tampering and simulation gating. PostgreSQL verified additive provisioning over earlier snapshots and retained the sensitivity explanation after API restart. No migration was applied to the running demo.

## Phase 10F local session and analytics verification

The Phase 10F working tree passed 410 Python and 16 Playwright tests without failure or skips. Python includes 371 backend tests, 23 of them PostgreSQL, and 39 offline tests. Backend statement and branch coverage were 97.16% and 91.24%. Ruff, strict mypy, TypeScript, Oxlint, pip check, Vite production build and Git whitespace checks passed. npm audit reported zero vulnerabilities. Starlette emitted one TestClient deprecation warning and Chrome test startup reported the NO_COLOR/FORCE_COLOR precedence warning.

Tests checked disabled access, unsafe profiles, non-loopback and cross-origin requests, missing fetch markers, forwarded headers, operator/auditor isolation and replay after sign-out. Real Chrome exercised automatic local entry, protected tools and proposals, denied auditor pages, logout, and manual auditor sign-in. Archive and fictional aggregates regenerated byte for byte. [Evidence and denominators](published_archive_analytics.md)
