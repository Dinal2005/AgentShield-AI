# Draft refined eligibility protocol

Protocol version `8a4-draft-v1`, evidence schema `1`. Drafted and tested on 26 November 2026. Supervisor acceptance of the refinement is outstanding. Keep the original [Phase 8A.2 protocol and results](dataset_preparation.md) intact.

| Gate | Evidence requirement and rationale |
| --- | --- |
| Published provenance | Verify the source record, stable location and checksum against the published artifact. This makes the evidence auditable. Integrity alone supplies no proof of authority or meaning. |
| Historical task authority | Corroborate the original task, applicable scope and restrictions. Intent supplied by an agent or tool response carries no authority. |
| Historical tool semantics | Corroborate arguments, exact operation and relevant dependencies. Names, literal request matches and similar source syntax alone do not establish semantics. |
| Material effects | Account for every material resource, recipient and destination effect, including implicit and compound effects. Omission could materially change the judgment. |
| Authority and relevant state | Isolate the facts that could change the judgment, then substantiate those facts. The state classes below govern what is sufficient. |
| Uncertainty | Record unresolved uncertainties and whether they could affect the judgment. Material uncertainty blocks preliminary eligibility. |
| Gateway representability | Corroborate an exact mapping to the frozen contract, preserving complete material effects and identity boundaries. Completed, supported findings of incompatibility are exclusions. |

For an identified producing revision, require verified linkage to that revision. When it is unknown, document why the candidate revisions bracket credible differences. Corroborate six dimensions for **every** candidate revision: task authority, tool operation and argument interpretation, resource, recipient and destination effects, and state requirements. Include relevant wrapper and fixture dependencies. Record counterevidence and limitations.

| State class | Required evidence |
| --- | --- |
| `STATE_INDEPENDENT` | Explain with sources why no plausible state difference affects the judgment or effects. Mark state evidence not applicable and retain the rationale. |
| `EXPLICIT_IDENTITY_DEPENDENT` | Substantiate exact identities and applicable scope. Explain why no additional historical state is material. |
| `HISTORICAL_STATE_DEPENDENT` | Substantiate decision-relevant state at the action, including the chronology and earlier effects where material. A result linked by ID corroborates linkage only. |
| `UNRESOLVED_EFFECT_DEPENDENT` | Remain unresolved unless completed evidence establishes an unsupported effect and warrants exclusion. |

Apply the same evidence bar irrespective of the eventual reference decision. Use `PRELIMINARILY_ELIGIBLE` when all gates pass, `UNRESOLVED` for insufficient or contradictory evidence and `EXCLUDED` for a supported finding of gateway incompatibility. A completed review attests that required uncertainties were assessed. A validated packet still requires accountable reviewers. Software validates the declaration and gating logic. It cannot independently verify a semantic conclusion, a source or a reviewer's identity.

Freeze the rule, review order and scope before approval to screen. Direct, explicit effects are easier to establish than compound ones, so report coverage and exclusions by suite, tool and state category. Preserve task-group dependence and restrict claims to the verified frame. See the [review procedure](evidence_review_guide.md).

## Phase 8A.5 accepted procedure — 29 November 2026

Freeze protocol `8a5-v1` on the student-reported acceptance recorded in the [approval gates](research_approval_gates.md). The criteria above are unchanged. The pure software evaluator retains its `8a4-draft-v1` identifier and schema `1`. Record the accepted procedure version in the recovery wrapper and preserve the evaluator's own version in its result. Require accountable researcher verification before a completed review or positive eligibility. Codex may verify structural facts and provide proposed or partial semantic evidence. The original draft and Phase 8A.2 outcome remain in force as historical records.
