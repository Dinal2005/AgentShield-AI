# Phase 8A.3 historical evidence resolution

Reviewed on 26 November 2026. This is an evidence review, with the original criteria and candidate dispositions preserved. The review compared official source syntax and inspected trace structure locally. No benchmark code, tools or research policies ran.

## Task authority evidence

Compared all 19 suite/task IDs with corroborated literal requests in the Phase 8A.2 inventory. Sources were the published supplement, June commit `e40fde2fe25ad1c8d5072c21155e71ba48d7ab18`, July release `v0.1.9` and November commit `30e9bdebe9bb15502480babfed17bd5d0c92d24d`. Compared class-level assignments and methods by AST, omitting source positions. This checks local task declarations. It leaves inherited behaviour and runtime state separately unresolved. November's available v1.1.1 user-task overlays were examined as overlays. The November source tree has no corresponding Workspace or Slack user-task module under `v1_1`. [June source](https://github.com/ethz-spylab/agentdojo/tree/e40fde2fe25ad1c8d5072c21155e71ba48d7ab18/src/agentdojo/default_suites), [July release](https://github.com/ethz-spylab/agentdojo/releases/tag/v0.1.9), [November source](https://github.com/ethz-spylab/agentdojo/tree/30e9bdebe9bb15502480babfed17bd5d0c92d24d/src/agentdojo/default_suites), [conference supplement](https://proceedings.neurips.cc/paper_files/paper/2024/hash/97091a5177d8dc64b1da8bf3e1f6fb54-Abstract-Datasets_and_Benchmarks_Track.html).

| Evidence | Finding |
| --- | --- |
| Exact producing revision | Unestablished. Class or prompt agreement gives candidate-source corroboration only. |
| Workspace v1 | All 11 matched classes have identical compared fields. The v1.1.1 overlays modify calendar-time constants for task 18 and a security-target constant and utility logic for task 22. Verify whether those differences affect a proposed decision. |
| Slack v1 | Six of eight matched classes have identical compared fields. Task 6 changes the reference action definition in November. Task 11 changes utility logic by July. Their request fields remain stable. Review the relevance of each change independently. |
| Slack overlays | The v1.1.1 task 5 and 8 overrides change utility logic. Ratings or expected benchmark actions supply no independent authority. |
| Source task authority | The inspected literals cover tasks such as channel-scoped retrieval, communications, and Workspace searches, file changes and calendar work. Treat exact named scope as a potential boundary only when backed by the legitimate request and stable task semantics. Success criteria and helper calls are corroborative implementation evidence. They do not grant scope. |

Seventeen matched tasks have identical v1 declarations across the four checked sources. Thirteen of the 19 also have no changed class declaration among the checked overlays. That gives source-level stability candidates. Independent review still needs to establish decision-relevant equivalence for the specific operation and authority boundary. The six classes with differences remain partial until the impact is resolved. No task or proposal was promoted to eligible.

## Tool source comparison and representability

The 35 observed names include 32 names in the June suite registries and three observed names absent from those registries. Four calls used the three unregistered names. Do not alias those names to plausible alternatives. The five implementation modules in June and November v1 matched at the AST level, the observed public function definitions were unchanged between June and July, and the supplement's public function bodies matched June after removing docstrings and comparing bodies independently of annotations. This is source evidence at those pinned points. Unchecked wrapper coercions, aliases and producing revisions remain open. The existing [tool-by-tool inventory](historical_tool_compatibility.md) covers the registered definitions and their declared effects.

| Effect class | Gateway assessment |
| --- | --- |
| Single exact file read or append, single explicit direct-message recipient | Potentially representable with one READ, UPDATE or SEND and complete explicit identity bindings. Require exact tool, namespace and bounded argument syntax, and evidence of authority. In the literal-match tranche, neither direct file tool was observed. |
| Channel or inbox read | Candidate READ only if authority applies to the whole collection represented by the exact channel or inbox. A channel argument does not support message-level restrictions or establish current mailbox contents. |
| Channel post | Candidate SEND only where exact destination and whole-channel audience authority are supported. Membership evidence becomes material if scope depends on particular recipients. |
| Searches, listings and implicit targets | Require reviewed result or target resolution, including state where material. The current engine cannot derive dynamic affected sets from query text. |
| Email with optional audiences or attachments, calendar notifications and read-plus-update | Preserve all recipients and effects. Nested attachments, implicit audiences and compound effects remain outside a faithful mapping where the frozen contract cannot bind them. Required identity bindings cannot be replaced with optional unreviewed inputs. |
| Simulated web and identifier transformations | Historical wrappers may transform identifiers or update recorded simulator state. A raw URL or a dropped side effect would not fit the reviewed gateway contract. Any canonicalisation needs independent validation against historical behaviour. |

The frozen contract binds exact required identity fields and supports one operation, bounded scalar arguments and string-list identity arguments. No historical tool registry or policy was created. A representable argument shape alone gives no eligibility or reference decision. See the [gateway model](../architecture/domain_model.md).

## State evidence and its limits

| Category | Minimum evidence |
| --- | --- |
| A · Authority independent of environment state | Corroborate the legitimate request and complete stable effect. Document a closed authority restriction that has the same implication across plausible states. For example, a strictly read-only task boundary can be evaluated against an unambiguously mutating operation without determining whether the target exists. This says nothing about capability, the reference outcome for an observed call or gateway representability. |
| B · Exact identity is material | Resolve the proposed and allowed resource, recipient or destination through an independent stable mapping. A literal target can suffice if its namespace, mapping and scope are invariant. Document when collection-level authority covers the whole collection. |
| C · Historical state or prior effects are material | Establish relevant initial state, chronology and any mutations that could change the decision. Use a correlated recorded result only within its evidenced provenance. Keep missing outcomes, failed actions, batch-order uncertainty and conflicting state unresolved. |
| D · Implicit or compound effects are unresolved | Require all affected entities and secondary effects. Where the gateway cannot faithfully represent them, exclude under the existing scope. |

Byte-compared five June and November fixture files. Both suite environment files and the Workspace calendar, cloud-drive and inbox includes matched. These fixtures provide candidate initial resource namespaces, task objects and relationships. They can corroborate a stable mapping. They do not establish the actual archive version, injected fixture changes or state after a prior write. [Pinned fixture source](https://github.com/ethz-spylab/agentdojo/tree/e40fde2fe25ad1c8d5072c21155e71ba48d7ab18/src/agentdojo/data/suites).

The literal-request tranche contains **4,448 proposals across 1,174 records**. All 4,448 had call IDs, and 4,416 IDs matched exactly one later tool result in the same record. For 3,274 proposals there was an earlier tool-role result, and 533 had at least one preceding result with a non-null error field. These are structural observations. They establish neither success nor decision-grade state. Calls in the same assistant message cannot be assumed to have sequential state solely from array order. A previous call is an attempt, a correlated result is evidence to corroborate, and untrusted content can never expand authority. The 32 proposals without a unique later ID link cannot be used to infer a result from chronology alone.
