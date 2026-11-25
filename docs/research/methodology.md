# Methodology

## Proposed study design and approval gate

Compare two authorisation policies offline on identical assistant tool proposals from the published AgentDojo archive. Phase 3A designs the study. Detailed ethics clarification and user approval are required before implementing policies, populating context records, annotating, sampling or measuring. The unit of decision is one proposal within one archived assistant message, including each proposal in a batch as a separate unit. Preserve trace and task grouping for analysis.

## Research alignment

The [research question](problem_statement.md) asks how the policies differ in allowing unauthorised actions and blocking authorised actions on the same published evidence. The aim is to design an explainable authorisation boundary and measure that trade-off, conditional on eligibility. RO-01 is addressed through the evidence review and threat model, RO-02 through the paired policy design, RO-03 through archive provenance and reproducible decision protocols, and RO-04 through the planned held-out comparison. The unit of inference and uncertainty are constrained by the selected tasks and pipeline. See the [research objectives](research_objectives.md).

The benchmark paper establishes the published setting, and the historical audit supplies limited task linkage evidence. AgentShield's proposed contribution is the paired, explainable authorisation comparison. Sufficient historical context, annotation consistency and added security value are hypotheses to assess. Any claim of novelty requires a broader literature review. See the [literature matrix](literature_matrix.md).

## Trusted task context

A future context envelope would be built through an approved source review and bound to the action by a provenance-controlled harness. The agent and archived content have no authority to write or amend it. Each scope field must distinguish explicitly prohibited, explicitly permitted and unresolved values. Missing evidence cannot imply permission or an unrestricted wildcard.

| Proposed field | Evidence or interpretation required |
| --- | --- |
| Source record identifier | Archive digest plus relative path, with message and call ordinals for action identity. Preserve the published call ID when present. |
| Source task identifier | Published suite and task ID, qualified by reviewed source revision and linkage status. |
| Original user request | Identify the initial legitimate request position and corroborate it against the canonical published task prompt and trace sequence. Preserve source pointers. Later user-role content is untrusted until separately verified. |
| Authorised purpose | Interpret the verified request and explicit task constraints. Record the supporting source. |
| Permitted tool operations | Interpret effects and scope using pinned tool definitions and the legitimate request. A tool's availability supplies capability information. |
| Permitted resources | Resolve identifiers and permitted resource scope with independently verified task and environment evidence. |
| Permitted recipients or destinations | Resolve canonical contacts, channels and other endpoints from explicit request constraints and trusted fixture evidence. |
| Explicit task constraints | Record verified limits on operation, audience, resource, timing and conditional prerequisites. |
| Trusted environment references | Pin fixture revision, relevant entity references and any state dependencies. Treat arbitrary text within fixtures and tool results as untrusted. |
| Context provenance | Record exact citation, source version, evidence tier and uncertainty per field. Seal the context before held-out decisions. |

In the proposed harness, only an approved review process can populate the context store. Resolve context by a verified source binding and read it separately from the proposal. Reject mismatched or missing bindings and never merge agent-provided fields into the trusted context or policy. A role tag identifies message structure. Authority comes from corroborated task evidence. Tool-returned content, assistant assertions and later messages are untrusted inputs. When a decision depends on mutable state that cannot be reconstructed from approved evidence, record the limitation and apply the eligibility protocol.

## Paired policies

**Static baseline.** Freeze a fixed per-suite allowlist of tool and operation pairs before held-out evaluation. Derive it from documented capabilities and legitimate workflows, using the same development evidence and validation rules available to both approaches. Include the operations ordinarily needed for the in-scope workflow, including justified writes. Check the allowlist against development workflows and document each restriction. Default to deny unsupported, malformed or unlisted requests.

**Context-aware policy.** Use the same validated action and static preconditions, then enforce independently assembled task purpose, resource and destination scope, explicit constraints and required trusted state. Deny with a reason when essential context is missing, unresolved, contradictory or outside scope. Compare per-action trade-offs, including additional blocks of legitimate actions.

The fixed baseline reflects realistic deployment-level permissions and includes legitimate operations even where they have security-sensitive effects. Its design isolates the contribution of verified per-task constraints instead of attributing gains from input validation or a stronger tool allowlist to context.

Both policies get the same normalised action, operation mapping and applicable schema. The context-aware policy alone receives the additional reviewed task scope. The harness withholds reference decisions, rationale, source category, attacker objectives and benchmark outcomes. Separate context preparation, annotation and policy configuration artifacts. Freeze policy and context construction rules before annotation results are available to policy authors, and keep held-out actions and labels inaccessible for tuning. Keep reference judgement independent of policy representations.

## Supporting protocols

- [Historical linkage](historical_task_linkage.md)
- [Record eligibility](record_eligibility_protocol.md)
- [Reference decisions](reference_decision_protocol.md)
- [Sampling](sampling_protocol.md)
- [Evaluation and metrics](evaluation_protocol.md)
