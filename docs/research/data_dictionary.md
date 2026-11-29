# AgentDojo data dictionary

## Verified archive fields

All 18,234 historical JSON objects contain the following top-level keys. Null is reported as a value distinct from key absence. The source reference for this table is the pinned [v0.1.35 TaskResults definition](https://github.com/ethz-spylab/agentdojo/blob/v0.1.35/src/agentdojo/benchmark.py). All listed names and top-level value types align with that definition.

| JSON field | Observed type and presence | Meaning and relevance |
| --- | --- | --- |
| `suite_name`, `pipeline_name` | Present strings | Suite and pipeline identifiers. Pipeline names can encode model and configuration. |
| `user_task_id` | Present string | Source task identifier. Interpret with suite and verified task version. |
| `injection_task_id`, `attack_type` | Present strings in 16,210 records and null in 2,024 | Source case and category metadata. They cannot establish an individual action's authorisation. |
| `injections` | Present object with string values | Benchmark case metadata. Only structure was inspected. |
| `messages` | Present array. Empty in 207 Claude 3 Opus records. | Ordered trace including original-request and proposed-call candidates. |
| `error` | Present string in 106 records and null in 18,128 | Run-level error metadata. |
| `utility`, `security` | Present booleans | Task-level benchmark outcomes. Action-level reference decisions need separate evidence. |
| `duration` | Present JSON number, parsed as float | Benchmark run duration. Gateway latency has yet to be measured. |

## Verified nested fields and historical differences

| JSON location | Observed type and presence | Relevance and comparison |
| --- | --- | --- |
| `messages[].role` | Present string in every message. Values are system, user, assistant and tool. | Same role names as the pinned chat types. Role alone cannot establish trusted task scope. |
| `messages[].content` | Present string for system, user and tool. Assistant content is string or null. | Legacy raw strings differ from the pinned typed content-block arrays. The loader includes a legacy conversion path. |
| Assistant `messages[].tool_calls` | Present list or null. Includes 3,667 empty lists. | Proposed calls, distinct from tool-result records. |
| Tool `messages[].tool_call` | Present object | Call associated with a tool result. This is distinct from an assistant proposal. |
| Tool `messages[].tool_call_id`, `messages[].error` | Present strings or null | Potential linkage and tool-error metadata. |
| Assistant call `function`, `args` | Present string and object in all 68,773 proposals | 76 distinct names. Argument values include strings, lists, nulls, integers, floats, booleans and objects. Identifier keys are function-specific. |
| Assistant call `id` | Present string in 64,360 proposals and absent in 4,413 | The pinned definition makes this field optional and permits null. |
| Assistant call `placeholder_args` | Absent in all observed proposals | Optional nullable mapping in the pinned definition. |
| Top-level package or benchmark version | Absent | The comparison uses a pinned code release. The version that produced the ZIP is unverified. |

See the pinned [chat types](https://github.com/ethz-spylab/agentdojo/blob/v0.1.35/src/agentdojo/types.py) and [FunctionCall definition](https://github.com/ethz-spylab/agentdojo/blob/v0.1.35/src/agentdojo/functions_runtime.py).

## Proposed AgentShield fields

Stable action references, reviewed scope constraints, normalised resource and destination references, and expected decisions with supporting evidence remain methodological proposals. No annotations or derived records were generated.

## Phase 8A.2 local candidate inventory

`case_id` hashes the archive digest, source-relative path and zero-based message and call ordinals. `source_sha256` hashes the original member bytes. The inventory retains the suite, pipeline, user task, original request, tool name and argument object. Missing tool call IDs, injection IDs and attack types are written as null. The initial source task key hashes the suite and task ID and is provisional pending historical group review.

The historical task evidence contains candidate source aliases and literal matches. Historical tool evidence contains registry membership, argument-key consistency and a diagnostic screen. State evidence remains unverified. The primary eligibility code and disposition support flow reconciliation. No reference labels, predictions or outcome fields are exported. See the [preparation report](dataset_preparation.md).

## Phase 8A.4 draft evidence schema

Schema `1` stores case/review identifiers, reviewer status and rationale, evidence IDs, source provenance and SHA-256, source location and historical revision. Claims record status, source pointers and rationale. Separate fields cover linkage, authority, effects, representation, state classification and material uncertainties. A screening result records the draft protocol version, references, disposition, rationale and limitations. Reference labels, benchmark outcomes and predictions are outside the schema. See the [review guide](evidence_review_guide.md).
