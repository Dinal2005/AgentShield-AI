# Static and context-aware architecture comparison

Both engines consume a validated, canonical proposal and versioned registry and policy. Shared checks preserve a fair common baseline in software. The product endpoint uses the contextual engine. A paired research runner remains unverified.

| Dimension | Static | Context-aware |
| --- | --- | --- |
| Inputs | Proposal, registry and suite/tool/operation allowlist | Shared baseline plus separately provisioned task, identity, scope and time evidence |
| Granularity | Exact suite/tool/operation | Same operation checks plus purpose, trusted conditions and declared affected identities |
| Task / resource scope | No task-specific scope evaluation | Exact caller/task/suite binding and named resource checks |
| Recipients / destinations | Operation permission only | Check every declared recipient and destination independently |
| Validity | Versioned policy and registry integrity | Shared checks plus current context revision, freshness and revocation rules |
| Explanations | Typed results and redacted reasons | Same result contract, with contextual reason and traceability |
| Failure | Baseline default denial on unsupported or ungranted action | Fail closed on missing, stale or contradictory trusted context. No automatic static fallback |
| Complexity | Smaller input and provisioning surface | Additional lifecycle, evidence and complete effect-mapping requirements |
| Operation | Framework-independent comparator | Operational path uses context leasing and mandatory journalling |

Synthetic tests demonstrate that contextual checks deny additional classes of out-of-scope proposals within configured examples. These cases document behaviour under stated inputs. The evidence provides no estimate of relative attack blocking, legitimate acceptance, precision, recall or F1. [Engine design](../architecture/policy_engine_design.md), [service boundaries](../architecture/authorisation_service.md), [diagrams](../architecture/uml_diagrams.md).
