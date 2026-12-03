# Consolidated security evaluation

This review concerns the local decision gateway and its synthetic regression evidence. SEC-001 through SEC-009 and their historical dispositions remain in the [security verification record](security_verification.md).

| Security property | Threat | Implemented control | Verification evidence | Remaining limitation |
| --- | --- | --- | --- | --- |
| Default deny | Unsupported, unpermitted or ambiguous action | Exact suite, registry and rule matching, with fail-closed outcomes | Static engine and context-aware suites | Covers the declared tool universe. |
| Least privilege | Broad caller or database access | Suite entitlement, capability-scoped audit and append-only runtime SQL role | HTTP and real role regressions | Administrator privileges and retention are outside runtime enforcement. |
| Context isolation | Caller substitutes privileged facts or reads another principal's state | Controlled provider, exact caller/task/suite checks and revision binding | SEC-001, SEC-004 and service isolation tests | Process-local context lifecycle. |
| Exact identity | Aliases or weak matching widen effects | Typed canonical namespace and exact matching | Proposal, registry and scope regressions | Historical identity evidence and mapping remain external prerequisites. |
| Resource scope | Action reads or modifies an out-of-scope object | Validate all declared material resource identities | Context engine and fictional Doc-A/Doc-Z integration | Dynamic and undeclared effects are outside verification. |
| Recipient and destination scope | Data routed to an unapproved target | Independent typed checks for all mapped recipients and destinations | Context-aware multi-target regressions | Complex historical effects need a faithful reviewed model. |
| Untrusted input | Ambiguous or injected fields affect authority | Strict proposal contract, duplicate-key rejection, size/depth limits and separated context | SEC-003, API and proposal tests | This boundary does not sanitise or defend all upstream model inputs. |
| Policy integrity | Malformed or mismatched snapshots change decisions | Typed immutable registry/policy checks and digests | SEC-002, SEC-005 and configuration tests | Trusted provisioning remains necessary. |
| Expiry and revocation | Stale or revoked grants influence decisions | Context validity, revision and fact freshness checks plus credential recheck | SEC-004, SEC-008, timed service regressions | Check-to-use races and distributed revocation remain open. |
| Audit persistence | Missing or altered decision evidence | Mandatory transactional append and restricted retrieval | SEC-007, SEC-009, real commit, rollback and restart tests | Ambiguous commit acknowledgement and privileged mutation are possible. |
| Failure handling | Infrastructure error emits permission or leaks details | Redacted errors, no implicit storage or static-engine fallback and mandatory journal success | API and PostgreSQL fault evidence | Browser abort may leave a committed request, and retry is non-idempotent. |

The prototype has no tool execution adapter. Demonstrated policy checks constrain proposals with provisioned context. Production deployment, formal verification and real-world attack prevention remain outside this evidence.

## Phase 10E security review

The final review checked revocation, ownership, context and classification provenance, scope, validated request fields, redacted explanations, acknowledged audit commits and local simulation replay protection. Defensive comparison integrity guards remain partly uncovered. Recorded limits include process-local authority, ambiguous transaction acknowledgement and non-durable receipts. Destination and verified conditions remain test-harness evidence. [Final verification](../submission/final_verification_report.md) · [Known limitations](../submission/known_limitations.md)
