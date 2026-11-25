# Non-functional requirements

## Draft requirements

| ID | Proposed requirement | Planned verification | Objective |
| --- | --- | --- | --- |
| NFR-01 | Separate trusted task context from input supplied by agents or external content. | Boundary tests check that proposed actions cannot redefine policy constraints. | RO-02 |
| NFR-02 | Minimise the sensitive information retained in decision logs. | Review retention fields and check outputs for unnecessary payload data. | RO-02 |
| NFR-03 | Make policy decisions repeatable for a given validated input, trusted context and policy version. | Repeat decision tests with the same inputs and compare outcomes and rule identifiers. | RO-03 |
| NFR-04 | Store configuration outside code and keep credentials out of version control. | Review configuration and Git ignore behaviour. | RO-02 |

Performance targets, retention rules and final verification criteria are pending review.
