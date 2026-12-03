# Published AgentDojo outcome analytics

Phase 10F describes the checksum-pinned author archive. These are descriptive counts across published files, pooled over the available suite, task, attack and pipeline configurations. Runs are unevenly distributed and can share tasks. This is neither a controlled comparison nor a reproduction of the paper's model-level estimates.

## Source fields and denominators

AgentDojo's paper defines benign utility, utility under attack and targeted attack success at the task or security-case level. Its execution and result schema describe utility as the user-task outcome and security as a separate benchmark result. The reference implementation treats benign security as true and handles denial-of-service as a special case. Some error paths can still populate outcome flags. The archive's producing revision remains unidentified, so the analytics retain the raw Boolean meaning and do not reclassify an attack or impute missing values. [Paper §3.4](https://arxiv.org/html/2406.13352v3#S3.SS4) · [Upstream result schema](https://github.com/ethz-spylab/agentdojo/blob/main/src/agentdojo/benchmark.py)

- The benign cohort is the paired absence of attack and injection metadata as corroborated by the archive path. Remaining records are adversarial.
- `suite_name` identifies the task suite. `pipeline_name` identifies a logged pipeline and may include a model and defence configuration. `attack_type` is the recorded benchmark category. `error` is a run-level diagnostic string or null.
- Outcome denominators are valid Boolean values in each cohort and field. Null or absent outcomes are missing. Other types are invalid. Error-marked records retain their flags, with a separate error-free tally in the snapshot.
- Tool counts count assistant `tool_calls` entries, including repeats, regardless of execution or policy. Only bounded identifier labels are exported. No message body, call arguments, error strings or case IDs enter the output.

| Cohort | Records | Proposed calls | Utility true / false | Security true / false | Recorded errors |
| --- | ---: | ---: | ---: | ---: | ---: |
| Benign | 2,024 | 6,404 | 1,104 / 920 | 2,024 / 0 | 13 |
| Adversarial | 16,210 | 62,369 | 7,508 / 8,702 | 4,028 / 12,182 | 93 |

All four outcome fields by cohort had zero missing or invalid values. The benign security total is a recorded baseline flag. It has no targeted attack denominator. Across the adversarial archive the raw security-true share is 24.85%, with 3,935 true flags among 16,117 records without a recorded error. The mix includes attack types with different security semantics. These figures are not action-level safety or AgentShield denial rates.

Suites total 4,080 banking, 3,146 Slack, 4,032 travel and 6,976 workspace records. The snapshot includes 17 pipeline identifiers, 15 adversarial attack categories plus the benign bucket, and 76 proposed tool identifiers.

## Reproduce and reconcile

```sh
.venv/bin/python -m experiments.archive_outcomes datasets/raw/runs.zip .venv/archive-outcomes.json
cmp docs/evaluation/agentdojo_archive_outcomes.json .venv/archive-outcomes.json
.venv/bin/python -m experiments.fictional_outcomes .venv/fictional-outcomes.json
cmp docs/evaluation/fictional_outcomes.json .venv/fictional-outcomes.json
.venv/bin/python -m experiments.preparation.validate datasets/processed/phase8a2
```

An independent repeat used the root archive copy and produced byte-identical output. The 18,234 records and 68,773 proposals reconcile with the prior inventory. The scoped preparation retains 3,827 records, 14,079 proposals, 13,230 unresolved, 849 excluded and zero preliminary eligible. The detailed review remains 95 distinct proposals with zero verified eligible.

The fictional snapshot obtains real decisions from the isolated comparison API for seven scenarios and eleven preset proposals. Static permitted 11 and denied zero; contextual permitted five and denied six, with six differences. The snapshots deliberately omit volatile measurements. No AgentShield benchmark approval or denial rate is available. [Published aggregate snapshot](agentdojo_archive_outcomes.json) · [Fictional aggregate snapshot](fictional_outcomes.json)
