# Functional requirements

## Draft requirements

| ID | Proposed requirement | Planned acceptance evidence | Objective |
| --- | --- | --- | --- |
| FR-01 | Validate the fields required to describe a proposed tool action. | Valid and invalid requests produce the specified outcomes. | RO-02 |
| FR-02 | Evaluate the tool name against the configured static permissions. | Allowlisted and unlisted tools produce their expected decisions. | RO-02 |
| FR-03 | Evaluate the proposed action against trusted task context and applicable tool, operation, resource and destination restrictions. | Each applicable restriction changes the decision when violated. | RO-02 |
| FR-04 | Return an authorisation outcome and rule-based explanation without executing the action. | The response identifies the governing rule and the test observes no tool execution. | RO-02 |
| FR-05 | Compare both policies offline on the same eligible published records. | Approved evaluation evidence traces paired decisions to source identifiers and policy versions. | RO-04 |

Request schema, policy semantics and acceptance criteria are pending review.
