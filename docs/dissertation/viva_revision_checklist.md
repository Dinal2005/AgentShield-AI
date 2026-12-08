# Viva revision checklist

Use these prompts to prepare your own explanation and practise navigating the code and evidence.

- [ ] Locate the approved problem and research question. Explain why a tool proposal needs an authorisation decision. [Problem statement](../research/problem_statement.md).
- [ ] Trace a proposal through UI, API, service, policy and journal. Identify untrusted input and the separate source of trusted task evidence. [Diagrams](../architecture/uml_diagrams.md), [security architecture](../architecture/security_architecture.md).
- [ ] Compare static gates and contextual scope, including least privilege, stale/missing context and unresolved identity. [Policy design](../architecture/policy_engine_design.md), [policy source](../../backend/policies/).
- [ ] Rehearse bearer capabilities, request validation, owner-only lookup, auditor access, and HTTP errors versus evaluated outcomes. [API contract](../architecture/api_specification.md), [API source](../../backend/api/).
- [ ] Trace transaction commit, rollback and audit redaction. Explain runtime versus schema-owner access. [Database design](../architecture/database_design.md), [journal](../../backend/database/journal.py).
- [ ] Pick security tests you can explain from setup through assertion. Distinguish backend tests, browser fixtures and the live demo. [Security evaluation](../evaluation/security_evaluation.md), [verification report](../submission/final_verification_report.md).
- [ ] Review dataset provenance, historical source compatibility, action-level eligibility, and why task-level outcomes cannot supply action-level ground truth. [Provenance](../research/dataset_provenance.md), [tool compatibility](../research/historical_tool_compatibility.md), [eligibility results](../research/eligibility_feasibility_results.md).
- [ ] Explain what zero verified eligible proposals supports, and what additional evidence or approval future work would require. [Feasibility evaluation](../evaluation/dataset_feasibility_evaluation.md), [research gates](../research/research_approval_gates.md).
- [ ] Practise the fiction-only walkthrough and rehearse recovery if a demo port is busy. [Demo checklist](../submission/demonstration_checklist.md).
