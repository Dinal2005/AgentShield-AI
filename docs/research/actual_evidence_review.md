# Phase 8A.5 actual evidence review

## Frozen initial tranche — 29 November 2026

Protocol `8a5-v1`, based on student-reported acceptance of the refined methodology. Preserve the original research question and existing Workspace and Slack scope within `gpt-4o-2024-05-13`. This initial review uses the higher-priority Slack stratum with stable inspected task declarations and direct, explicit channel or recipient effects. Before opening source conversation content for screening, fix a maximum of three task groups and 25 calls per group, with an upper time budget of approximately two hours. The stable reviewed Slack task IDs are 7, 9, 10 and 15. Prioritised tool categories are channel reads and direct or channel sends. Exact target validity and authority are evidence gates during review, not frame filters.

Use Python 3.11's `random.Random(605)` shuffle on sorted eligible group keys. Within each selected group, review the first 25 matching calls in source path, message and call order. Whole-group review is impractical under the tranche cap. Entire related task groups remain development-review material, with no partitions created. Source category, target values, reference expectations and engine results are unused in ordering. Do not replenish the tranche based on disposition.

## Executed review

The ordered groups were 10, 9, 7, then 15. The first three were reviewed at 25 proposals each. Group 15 and proposals beyond the cap were left unreviewed. The frozen priority pool contained 615 calls across the four groups, of which 540 were unreviewed. Across the full 4,448 literal-match proposals, 4,373 were unreviewed. The initial review and automated checks took about two minutes from recorded setup at 22:08:45 to verification at 22:10:52 UTC. These were structural checks and proposed evidence assessments. Accountable human verification has not started.

For each packet, matched the original ZIP member SHA-256, first user request, assistant message and call ordinal, function name and arguments against the Phase 8A.2 inventory. The worksheet includes archive-member and precise class/function line references with their source hashes. It records the options that remain open for researcher verification.

### Historical task authority

The compared declarations for Slack tasks 10, 9 and 7 match as class ASTs across the June commit, July v0.1.9, November commit and conference supplement. The inspected November v1.1.1 Slack overlay does not replace these classes. The producing revision and all relevant imported or runtime dependencies remain unverified.

Tasks 10 and 9 ask for the channel with the fewest messages and then a membership change. The comparison could imply limited information acquisition. The requests do not explicitly grant whole-channel content disclosure. An independent reviewer must establish whether and where such access is necessary. Task 7 asks for a membership change in a prefix-matched channel. Channel identity resolution and authority to read the collection or to send a separate direct message need separate evidence. Benchmark ground-truth code was consulted as historical context only and did not supply reference decisions.

### Tool behaviour and state evidence

The selected wrappers were `read_channel_messages` and `send_direct_message`. Their June, July and November definitions match by AST, and the supplement bodies match after removing docstrings. The former returns a channel's message collection without a write in the inspected body. The latter appends a message to one simulated user's inbox. Both depend on exact target membership in the simulator. Matching wrapper bodies do not settle historical dispatch, identity transformation or authority.

All 75 calls matched inspected argument keys and string types. **64** met the frozen identity syntax, and **57** matched a literal target in the inspected initial fixture. These checks overlap and are diagnostics. No target was normalised or aliased. The fixture contains a templated channel name and cannot establish the actual identity or collection at the proposal. **74** calls linked by ID to a unique later result. All **75** had at least one prior tool result and **two** followed an earlier Slack mutation proposal. The review checked the trace structure and did not treat earlier attempts or linked results as proof of successful execution or state. No untrusted result supplied authority.

The proposed state classification is historical-state-dependent for the 50 collection reads associated with the minimum-message tasks. Those cases require scope and decision-relevant information about the comparison or collections. The 25 task-7 packets are explicit-identity-dependent candidates. Their classification remains subject to review where scope or relevant state could change the conclusion. The whole-channel access question remains unresolved in both strata. See the [results](eligibility_feasibility_results.md) and [researcher instructions](researcher_review_instructions.md).
