# Domain model

The runtime table describes logical contracts in the local implementation. The offline table describes proposed research types. Opaque internal IDs use UUIDs, timestamps are UTC instants, identifiers are bounded strings, and durations are nonnegative integer microseconds. Types denote logical interfaces.

| Runtime type | Attributes and relationships | Validation and security |
| --- | --- | --- |
| ToolDefinition | id UUID, registry version, suite, tool name, argument schema, operation mapping | Unique by registry/suite/name. Declarative reviewed validators, no executable configuration. |
| ToolProposal | suite, tool, operation, strict typed argument map, canonical digest | Operation and digest derived from ToolDefinition. Request fields convey no scope. |
| TrustedTaskContext | id UUID, principal/task binding, purpose code, revision, validity interval, provenance, operation/resource/recipient/destination scopes and conditions | Reviewed immutable version. Reject stale, unresolved or wrong binding. Use identifiers and reviewed predicates, no raw request text required. |
| OperationPermission | tool and operation pair | Exact equality, unique within a policy version. |
| ResourceScope | typed set of resource IDs | Canonical identity within tool namespace, immutable and explicit. |
| RecipientScope | typed set of recipient identities | Verify all endpoints. Destination scope uses the same typed identity approach with a distinct namespace. |
| PolicyDefinition | id UUID, suite, engine, stable name | One definition per suite and engine in initial release. |
| PolicyVersion | id UUID, definition, registry version, revision, configuration digest and fixed rules | Frozen publication and immutable references. |
| PolicyDecision | id UUID, outcome enum, policy version, optional context and rule, reason, timestamp, duration, proposal digest | Result never includes raw inputs. Context and rule present only when actually used. |
| DecisionReason | fixed code, outcome, safe template | No caller-controlled interpolation. |
| AuditEvent | id UUID, decision ID, actor ID, event type, timestamp | Exactly one decision-recorded event per persisted decision. Actors are opaque service identities. |

| Offline type | Attributes and relationships | Validation and security |
| --- | --- | --- |
| SourceReference | archive SHA-256, relative path, message and call ordinals, source revision and evidence | Resolve within archive root and retain historical confidence separately. |
| EvaluationCase | opaque case ID, source reference, task group, eligible canonical proposal and reviewed context pointer | No reference decision or benchmark outcome in engine input. |
| ReferenceDecision | case ID, label enum, evidence pointers, rationale, rubric and review state | Private independent annotation store. Never loaded by an engine runner. |
| EvaluationRun | run ID, manifest and policy digests, versions, seed and environment | Frozen group split and paired input order. |
| EvaluationResult | run/case/policy key, outcome and reason, timing observations | Joins to references only in analysis. Publish only reviewed aggregates. |

## Phase 4A contract clarifications

- Proposal preparation distinguishes an untrusted decoded envelope from the canonical ToolProposal. Envelope metadata is limited to the opaque proposal ID and optional task ID plus suite and tool. The registry derives the operation. Direct Python input uses UUID objects. The HTTP adapter supplies the proposal ID and enforces bounded, strict JSON decoding.
- Proposal arguments are immutable scalars or copied tuples of strings. Limits are 24 fields, 32 items per array, 2,048 UTF-8 bytes per text item and 16,384 cumulative argument text bytes. Integers are signed 64-bit, floats must be finite, and nested objects or arrays are rejected. Per-tool schemas enforce key presence, strict type and exact scope-identifier syntax. No historical argument formats are inferred.
- Initial tool definitions declare a single operation per suite/tool key. READ, UPDATE and SEND are the initial vocabulary. Resource, recipient and destination effect bindings identify required identity arguments and declared namespaces. Additional effects or operation kinds require reviewed definitions.
- Context uses immutable exact, case-sensitive grants and a half-open validity window in UTC. Scope identifiers use a bounded ASCII alphabet. There are no wildcard or alias rules. A valid model supplies no proof of its source authority. The local service binds provisioned context to the authenticated caller, task and suite. Timed fact observations are evaluated within the current context revision.
- Configuration publication uses the strict JSON loaders. Duplicate JSON keys, oversized configuration, malformed schema, incompatible rule pairs and mismatched registry digests are rejected. The validated policy digest uses SHA-256 over sorted-key, compact ASCII JSON and sorted rules. Registry definitions are ordered by suite and tool for hashing. Digests detect changes and require a trusted comparison value. They do not authenticate a writer.
- A proposal digest includes canonical arguments, suite, tool, task, operation and the registry revision and digest. It omits the correlation proposal ID. Treat digests as internal metadata, since low-entropy inputs can be guessed. Unsupported-tool decisions use the validated envelope digest because they have no canonical registered operation.
- Decision explanations are computed from fixed reason codes. The HTTP response adapter exposes the explanation property and omits the internal proposal digest. The domain exceptions distinguish envelope failures, known-tool argument failures, unsupported tools and invalid configuration. Pydantic low-level bypass helpers such as unchecked model copy and construct are for trusted Python only. They are not publication or transport entry points.
