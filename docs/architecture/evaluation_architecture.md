# Offline evaluation architecture

Proposed contracts. Sampling, annotation and evaluation require separate approval. Keep the original ZIP immutable and the raw directory ignored. Use an approved immutable source reference and verify its archive digest.

| Stage | Input and output contract |
| --- | --- |
| Source access | Read-only archive location and local digest to validated source pointers. |
| Eligibility | Source pointers and pinned rules to case candidates and private exclusion reason log. |
| Context preparation | Canonical task evidence to reviewed, versioned context snapshots. |
| Reference preparation | Independent evidence review to a restricted case-ID keyed reference file including ambiguity. |
| Fixed manifest | Freeze group split, case order, seed, inputs, source/registry/policy digests and approved context pointer. Keep reference file out of runner configuration. |
| Static evaluation | Canonical proposal and frozen rules to decision and timing keyed by run and case. |
| Context-aware evaluation | The same proposal digest, baseline permissions and approved context to a second decision and timing. |
| Metrics and statistics | Analysis process alone joins paired results to references. Record missing or ambiguous cases and use the approved clustered analysis. |
| Export | Versioned run metadata and reviewed aggregate tables. Suppress raw data and labels. |

Freeze policies before held-out execution. Record Python, code and dependency versions, environment, clock protocol and input digests. Verify expected case pair completeness and matching proposal digests before joining references. See [sampling](../research/sampling_protocol.md) and [evaluation protocol](../research/evaluation_protocol.md).
