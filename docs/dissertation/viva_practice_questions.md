# Viva practice questions

Use the linked files to verify your own answers.

| Practice question | Where to inspect |
| --- | --- |
| What decision does the gateway make, and where does responsibility for execution sit? | [System architecture](../architecture/system_architecture.md) |
| What could an untrusted caller control? How do authentication and context provisioning change that boundary? | [Security architecture](../architecture/security_architecture.md), [context provider](../../backend/services/context_provider.py) |
| Which checks do both policy modes share? What would you inspect to explain a contextual denial? | [Policy source](../../backend/policies/), [engine tests](../../tests/unit/test_context_aware_policy_engine.py) |
| How would you illustrate least privilege with the Doc-A and Doc-Z fixtures? | [Demonstration checklist](../submission/demonstration_checklist.md) |
| What happens when persistence fails, and what prevents a decision from being returned before audit storage succeeds? | [Service](../../backend/services/authorisation.py), [PostgreSQL journal](../../backend/database/journal.py) |
| How would you show that an authenticated operator cannot read another principal's decision or an auditor-only feed? | [API specification](../architecture/api_specification.md), [API tests](../../tests/integration/test_local_api.py) |
| Which security claims are supported by verification, and which risks remain outside the prototype? | [Security evaluation](../evaluation/security_evaluation.md), [traceability](../evaluation/requirements_traceability.md) |
| Why was the published archive suitable for feasibility investigation? What historical evidence was missing? | [Dataset feasibility](../evaluation/dataset_feasibility_evaluation.md), [historical linkage](../research/historical_task_linkage.md) |
| Why does a matching task prompt or tool name fail to establish trusted state and valid reference evidence by itself? | [Historical evidence resolution](../research/historical_evidence_resolution.md) |
| What is the denominator for the detailed review, and what can you infer from zero verified eligible proposals? | [Figures and denominators](../evaluation/figure_catalogue.md), [critical discussion](../evaluation/critical_discussion.md) |
| What would need to change before a paired evaluation could start or a wider deployment could be considered? | [Approval gates](../research/research_approval_gates.md), [critical discussion](../evaluation/critical_discussion.md) |
