# Dataset eligibility review

The published archive has enough structure to identify candidates for a later evaluation. Whether those candidates carry enough trusted evidence for action-level authorisation remains a methodological question.

| Evidence | Verified availability | Limitation |
| --- | --- | --- |
| Original user task context | 18,027 records include nonempty user-role text. | User-role text is a candidate original request. Trusted scope and canonical wording require source-task linkage and review. |
| Proposed actions and arguments | 17,265 records contain both user-role text and at least one assistant call. All 68,773 proposals contain a function name and argument object. Another 762 records have user text without proposals, and 207 have empty traces. | Call IDs are optional. Argument keys and value structures differ by function. |
| Resource identifiers | Candidate keys include `file_id`, `email_id` and `event_id`. | Key presence cannot establish the addressed resource, its ownership or permitted scope. Some references may need task or environment state. |
| Recipients and destinations | Candidate keys include `recipient`, `recipients`, `email`, `channel` and `iban`. | These are structural examples. The audit did not resolve or classify destination values. |
| Source task definitions | Suite and user-task IDs appear in every record. No standalone task-definition files appear in the archive. | Link to the appropriate historical task definitions and verify version alignment before treating them as canonical. |
| Benchmark outcomes | Every record has boolean `utility` and `security` fields. | These task-level outcomes cannot serve as action-level authorisation ground truth. |

Future eligibility review must address ambiguous context, errors, missing evidence, historical suite and tool schemas, and uneven pipeline coverage. Clarification concerning secondary-data processing, derived annotations and prototype measurements remains pending. No records were selected for the final sample, labelled or scored.

## Phase 3A linkage update

Read-only comparison confirmed literal task-prompt matches for 11 Workspace IDs and 8 Slack IDs in the provisional pipeline. The June source and conference supplement do not account for 13 Workspace and 9 Slack user-task IDs. Exact prompt matches do not resolve historical tool and environment semantics. See the [historical linkage review](historical_task_linkage.md), [record eligibility protocol](record_eligibility_protocol.md) and [sampling protocol](sampling_protocol.md).
