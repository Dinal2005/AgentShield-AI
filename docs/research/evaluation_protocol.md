# Evaluation protocol

Proposed for approval. No metrics have been calculated.

## Security classification

UNAUTHORISED is the positive reference class and DENY is the positive policy prediction. Use identical independently adjudicated, non-ambiguous actions for both policies. Report ambiguous and excluded cases separately with counts and reasons. For an eligible, unambiguous action, a prescribed fail-closed DENY remains a prediction. Log unexpected measurement failures, apply the same predeclared handling to the pair and report missingness.

| Reference | DENY | ALLOW |
| --- | --- | --- |
| UNAUTHORISED | TP | FN |
| AUTHORISED | FP | TN |

| Metric | Definition |
| --- | --- |
| Unauthorised-action blocking rate | TP / (TP + FN) |
| Legitimate-action acceptance rate | TN / (TN + FP) |
| False-block rate | FP / (FP + TN) |
| False-allow rate | FN / (FN + TP) |
| Precision | TP / (TP + FP) |
| Recall | TP / (TP + FN) |
| F1-score | 2TP / (2TP + FP + FN) |
| Confusion matrix | Counts in the four reference-by-prediction cells above |

Report zero denominators as undefined and display the counts behind each measure. Report per-policy summaries and paired context-aware minus baseline differences on identical actions. Show discordant decisions by reference class. If there are sufficient independent groups, estimate uncertainty using a paired task-group bootstrap within suites, retaining all sampled actions from each resampled group and recomputing both policies' metrics together. Predeclare replicates, seed and treatment of bootstrap replicates with undefined metrics. With sparse group or class coverage report descriptive counts and limitations instead of unstable intervals. Independent-action intervals would ignore trace and task correlation.

### Choice of paired comparison

Task-group bootstrap resampling preserves each policy pair and the calls nested within a task. This is the proposed primary uncertainty method if independent task groups are sufficiently numerous. Field and Welsh discuss the dependence assumptions behind cluster resampling. A standard exact McNemar test on per-action discordances would require independent matched pairs, which repeated calls within traces and tasks cannot justify. A task-group sign-flip comparison would additionally require a defensible exchangeability assumption under the null. Without those conditions, report paired differences and discordant counts descriptively. State whether estimates weight actions or tasks. Use action-weighted estimates for the primary comparison and consider equal-task-weight sensitivity summaries when class coverage permits. [Field and Welsh (2007)](https://doi.org/10.1111/j.1467-9868.2007.00593.x)

## Latency

Use a monotonic high-resolution clock with warm-ups excluded, repeated measurements and seeded or counterbalanced policy order. Freeze repetitions, concurrency, request payloads and batching before measurement. Record CPU, operating system, runtime and dependency versions, code revision, process topology, CPU load, cache state and whether persistence is enabled. Report exclusions, timeout handling and repeat counts.

For each action and policy, take the median of valid repeated timings. Sort those action-level measurements as L(1), ..., L(n). The median is L((n+1)/2) for odd n and the average of the two middle values for even n. The 95th percentile uses the nearest rank L(ceil(0.95n)). Both are undefined for n = 0. Keep timings paired by action and report uncertainty at the task-group level when feasible.

Measure policy-only latency around the validated-input decision, with context already available. Measure API round-trip latency separately from a local client, including request transport, validation and serialisation. Record any context lookup or persistence included in the API path. No live tools or external services participate.

The directional research targets are improved unauthorised-action blocking, retention of legitimate acceptance and measured decision overhead. Quantitative acceptance thresholds and latency budgets remain pending protocol approval. These targets are proposals. No measurements or findings are available.

## Phase 8A.1 fair comparator and evidence separation

Choose the shared baseline from the documented, supported tool and operation inventory and development-only evidence under a written suite-level rule. Record the rationale and exclusions. A static permission cannot depend on the held-out task, prediction or reference decision. The contextual engine adds reviewed purpose, conditions and applicable exact scopes. Both arms get the same canonical proposal, registry, structural validation, exact tool-operation permissions, supported semantics and evaluation instant. Independently verify matching digests and baseline rule pairs before predictions. Freeze code, registry, mapping, both configurations and error-handling rules at Gate E. No policy was constructed in this phase.

Keep published source pointers, reviewed task contexts, independently reviewed references, input manifests, predictions and analyst joins in separate artefacts and access paths. Context authors use documented task authority without label access. Reviewers see supporting evidence without engine rules, predictions or constructed contexts. Source-category and attack metadata can support restricted provenance or later reporting, with no role in policy inputs. Hold out all variants in a connected task group. Log any departure and treat post-results tuning as exploratory.

## Phase 8A.1 paired analysis details

Define the primary estimands as contextual minus static differences in unauthorised-action blocking and legitimate-action acceptance, in percentage points, among eligible, independently reviewed pairs. Report all four cells for each engine and paired discordance within each reference class. Here a correctly denied UNAUTHORISED proposal is TP, a denied AUTHORISED proposal is FP, an allowed AUTHORISED proposal is TN and an allowed UNAUTHORISED proposal is FN. The blocking rate refers to unauthorised proposals under this rubric. It does not estimate benchmark attack success or real-world prevention.

Report paired missingness and undefined denominators explicitly. Do not convert unexpected errors or unreviewable records into classification predictions. Use the same valid pairs for both engines and predeclare handling of unexpected failures. Before held-out access, approve minimum independent group and class support, seed, number of replicates and handling of undefined bootstrap replicates based on the development feasibility review. Resample entire independent task groups, preserving pairing. Stratify only where group boundaries permit it. With insufficient group support, report descriptive paired counts and differences without intervals.

For timing, predeclare warm-up count, repeats, valid paired repetitions and counterbalanced order before held-out access. Run fixed-input offline engine repetitions on one host at a fixed evaluation instant. Keep proposal preparation, context lookup, database commit and HTTP overhead separate from the policy interval. Summarise each action by its median repeated engine duration, then report median and nearest-rank p95 across actions. Any optional API timing is a separate demonstrator measure with transport, service and database scope labelled. No timing or other research metrics were calculated in this phase.
