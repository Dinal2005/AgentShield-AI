# Core authorisation service

Implemented on 26 November 2026 for controlled local software verification.

## Interfaces and execution order

AuthorisationService accepts a decoded proposal and a separate opaque identity handle supplied by the HTTP credential adapter. IdentityProvider resolves the handle to a VerifiedCaller with an authority, principal ID, exact suite entitlements and an exclusive expiry. InMemoryIdentityProvider is configured by trusted local composition code. Its handles are synthetic lookup keys and supply no production authentication guarantee.

The service checks the caller, validates an immutable ProposalInput, resolves one approved OperationalPolicy for the suite, and acquires the ContextProvider lease keyed by principal, task and suite. It checks caller validity again after acquisition. It passes the prepared proposal and separately assembled context to ContextAwarePolicyEngine and returns its decision only after DecisionJournal commits it. Missing and foreign contexts share the same outward treatment. Trusted binding data is sourced from the provider snapshot, never from an ordinary proposal. The engine owns baseline and task-scope semantics. Unsupported tools and policy denials retain their existing decision codes.

The Phase 3B design placed context lookup after baseline gates. This implementation opens the lease before engine evaluation to hold a consistent revision through journalling and avoid moving baseline logic into the service. The engine still applies baseline gates before consulting context. Policy selection is operational and server-controlled, so the earlier draft API engine field has been removed from the proposed operational request.

## Provisioning, revision and revocation

Trusted local setup retains InMemoryContextStore and gives the service only a lookup interface. Application object references are a local separation of responsibilities. Production administration requires an authenticated and authorised adapter.

Initial registration requires revision 1 and a unique context ID and principal/task/suite binding. A subsequent revision must advance by exactly one, preserve ownership and purpose, narrow or preserve grants and the validity window, and preserve existing conditions. Required conditions may be added. Each revision explicitly provides its own fact observations. Superseded revisions are replaced and cannot be selected by ordinary requests. Revocation targets the current revision and clears its facts. Repeat revocation of that revision is idempotent. Revocation is terminal for the context and binding in the local store.

The in-memory provider serialises lookup, engine evaluation and journal commitment against provisioning and revocation with one process-local lock. Journal and provider adapters must avoid re-entry on that lock. A concurrent revocation takes effect for later leased decisions. Earlier committed decisions remain historical point-in-time results. There is no distributed lock, durable lifecycle state, or guarantee over downstream use. A slow journal can delay other local requests. Production design must revisit transactional ordering, deadlines, revocation and changes between decision and use.

## Evidence and timing

ConditionObservation binds a strict boolean to an approved source and exact context revision. Provisioning rejects unknown sources and foreign observations. The lease samples one aware instant for caller validity, context validity and fact freshness. A fact is current when observed_at <= instant < expires_at. Missing or stale evidence cannot satisfy a required condition. If any observation for a name is stale, premature or misbound, withhold that name. Conflicting fresh values are rejected by the existing engine. Source authority, completeness and accuracy depend on trusted provisioning. Existing domain-only evaluation keeps its original timing. The service-prepared path measures registry canonicalisation and policy checks in the engine after service-level proposal validation, lookup and freshness filtering. Journal work and HTTP transport are excluded. No service or research latency measurement was made.

## Journal and errors

JournalRecord carries the audit ID, principal, optional context revision, policy ID, registry digest and redacted PolicyDecision. The decision carries its ID, outcome, reason, context reference, policy version, proposal digest, timestamp and processing duration. There are no original argument values or identity handles in journal records. The in-memory adapter inserts the decision and audit metadata as one entry and rejects duplicate decision IDs. Any journal exception prevents a response. The memory adapter is volatile. The PostgreSQL adapter below provides transactional durability. Neither adapter establishes cryptographic tamper evidence.

Unverified identity, invalid proposals, unusable configuration, provider failures and journal failures raise errors. Context missing, context invalid, unsatisfied facts, unsupported tools and permission denials map to the existing redacted decisions. Unexpected errors propagate without a decision. The [Phase 5A HTTP adapter](api_specification.md) maps errors and rejects duplicate JSON members. Production authentication remains pending. The static comparator remains separate from operational authorisation. Historical mappings, research preparation and evaluation remain independently gated.

## Phase 5B transaction integration

The PostgreSQL adapter implements the same append contract. The service holds its local context lease across the repository transaction and returns only after confirmed commit. A bounded synchronous pool and statement timeout constrain database waits. Ownership-filtered reads and keyset pagination live in the repository. Database transaction time remains outside engine duration. There is no transaction timing metric. See [database design](database_design.md) for atomicity, ambiguous commit outcomes and process-local revocation limits.

## Phase 10D fictional simulation

The contextual evaluator can return the exact immutable canonical proposal it used to build the decision. When both enterprise and simulation are enabled, the authorisation service retains that object inside the current context lease. Only after the mandatory journal acknowledges the decision and audit record does the service create and consume its one-use continuation. The continuation checks object identity, canonical digest, contextual engine, ALLOW and an explicit fictional tool-operation allowlist.

The continuation is process-local and has no HTTP representation. Historical decisions, static comparison results and caller-supplied outcomes cannot reach it. A receipt contains a new opaque ID and the fictional operation. It does not invoke any tool, and receipt state is not stored in PostgreSQL. A simulator failure preserves the recorded policy decision and returns a separate failure status.

This design narrows the decision-to-use window within the context lease. It does not provide cross-process revocation coordination, cross-request idempotency or exactly-once execution. If the journal reports an error, the continuation is withheld even when a connection failure makes the database commit state ambiguous.

## Phase 10D.1 resource sensitivity provenance

An optional immutable policy contract binds classification version and digest, a catalogue and per-purpose ceilings. Its keys are the exact resource namespace and canonical identity from the registry. The policy digest covers all sensitivity configuration. PostgreSQL stores that digest on the versioned policy row and journal records reference that policy. Policies without sensitivity retain their previous digest representation.

The contextual engine checks exact scope before applying the ceiling to every resource effect. Missing classification denies an otherwise in-scope proposal. Unsupported levels, conflicting entries or version and digest mismatches fail configuration validation. Caller-supplied arguments and UI summaries provide no classification authority.

Sensitivity denial uses the existing `TASK_SCOPE_VIOLATION` code and a fixed redacted explanation for excessive sensitivity or unavailable classification. The current PostgreSQL explanation column preserves these messages. Journal reads recognise the two closed sensitivity explanations only for that reason and otherwise derive the original message from the reason template.
