# Local demonstration checklist

- [ ] Start the provisioned PostgreSQL-backed API and Vite. Check gateway readiness and open the dashboard. [Setup guide](artefact_setup_guide.md).
- [ ] Sign in with a temporary auditor credential. Confirm the overview and fictional `read_document` tool.
- [ ] Open Authorisation Playground. Use the default `demo` suite, `read_document` and the prefilled task reference. Evaluate `Doc-A` and expect `ALLOW / ALLOWED_BY_POLICY`. Evaluate `Doc-Z` and expect `DENY / RESOURCE_OUT_OF_SCOPE`. Record both decision identifiers for the walkthrough. The gateway returns decisions and the proposals remain unexecuted.
- [ ] In Decision History, look up a decision by its identifier using the same principal. Session history covers the current sign-in only.
- [ ] Find both identifiers in Audit Logs. Use **Next page** if older records occupy the first page. The default view follows journal sequence.
- [ ] Inspect policy metadata and System Information. Use the API launch configuration and Alembic checks as evidence of PostgreSQL mode. Public health intentionally omits persistence mode.
- [ ] Sign out. With an operator credential, confirm audit access is restricted and the auditor's decision is unavailable. Finish by signing out and shutting down the local demo processes.

## Screenshot selection

| Evidence | Existing capture |
| --- | --- |
| Overview and session-scoped activity | [02 Overview](../evaluation/phase6-screenshots/02-overview.png) |
| Playground and fictional ALLOW | [03 Doc-A](../evaluation/phase6-screenshots/03-playground-allow.png) |
| Playground and fictional DENY | [04 Doc-Z](../evaluation/phase6-screenshots/04-playground-deny.png) |
| Owned decision lookup | [05 Decision History](../evaluation/phase6-screenshots/05-decision-history.png) |
| Auditor journal view | [06 Audit Logs](../evaluation/phase6-screenshots/06-audit.png) |
| Policy explanation and metadata | [07 Policy Comparison](../evaluation/phase6-screenshots/07-policy-comparison.png) |
| Health and system information | [09 System Information](../evaluation/phase6-screenshots/09-system.png) |

All ten existing captures were visually reviewed, including [01 Sign In](../evaluation/phase6-screenshots/01-sign-in.png), [08 Research Pending](../evaluation/phase6-screenshots/08-research-pending.png) and [10 Mobile Navigation](../evaluation/phase6-screenshots/10-mobile-navigation.png). Visible data comprise fictional fixtures, opaque operational identifiers and local timestamps. No credentials or confidential information were visible. Counts and timings are software demonstration observations. The policy comparison and research screens show explanatory or pending content.

## Enterprise demonstration

- [ ] Use the PostgreSQL enterprise profile and sign in as auditor. In the playground, evaluate positive DOC-01 and COM-01 presets and confirm fictional READ and SEND receipts.
- [ ] Evaluate HR-01, FIN-01 and COM-01 alternate presets. Confirm resource or recipient denials and absence of receipts. Try DOC-03 for expiry and FIN-02 for an unbound task.
- [ ] For DOC-04, both resources are in exact scope. Verify the PUBLIC catalogue is allowed and the RESTRICTED forecast is denied under the INTERNAL ceiling.
- [ ] Compare the DOC-04 alternate preset with both actual engines. Use the contextual decision ID to check owned history and the auditor's event after restarting the API.
- [ ] Show Research Evaluation and System Information. Keep the feasibility evidence, verification counts and fictional examples distinct. [Final screenshots](../evaluation/figure_catalogue.md#phase-10e-demonstration-captures)

## Credential-free assessor walkthrough

- [ ] Open the exact loopback dashboard origin using the memory-only local profile. Verify the local operator banner and evaluate a fictional proposal.
- [ ] Verify that Audit Logs and live Policy Comparison require auditor privileges. Sign out to revoke the local session. For persistent demonstration or audit, follow the authenticated PostgreSQL guide.
- [ ] On Research Evaluation, distinguish published benchmark flags, eligibility outcomes, hypothetical research measures and actual fictional AgentShield decisions. [Local profile and analytics setup](artefact_setup_guide.md#choose-a-demonstration-profile)
