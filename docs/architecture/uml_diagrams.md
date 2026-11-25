# Architecture diagrams

All diagrams describe the proposed design. Mermaid flowcharts express system context, use cases, activities and deployment informally. They do not carry formal UML actor, activity-token or deployment metamodel semantics. The [domain model](domain_model.md), [policy design](policy_engine_design.md) and [database specification](database_design.md) define contract details.

## 1. System context

```mermaid
flowchart LR
    Caller[Authenticated caller] -->|Proposes action| Gateway[AgentShield API]
    Gateway -->|Returns decision| Caller
    Reviewer[Authorised reviewer] -->|Provisions reviewed context| Control[Restricted provisioning workflow]
    Control -->|Trusted snapshots| Gateway
    Auditor[Auditor] -->|Reads redacted journal| Gateway
    Archive[Published archive] -->|Read-only source| Offline[Offline research harness]
    Researcher[Research team] --> Offline
    Offline -->|Approved aggregates| Dashboard[Optional dashboard]
    Dashboard -->|Runtime inspection| Gateway
```

## 2. Component architecture

```mermaid
flowchart TD
    UI[Optional dashboard] --> API[FastAPI adapter]
    API --> Service[AuthorisationService]
    Service --> Domain[Validation and policy domain]
    Service --> Ports[ContextReader, PolicyReader, DecisionJournal]
    SQL[SQLAlchemy adapters] -->|Implement| Ports
    SQL --> DB[PostgreSQL 16]
    Runner[Offline policy runner] -->|Imports| Domain
```

## 3. Use case model

```mermaid
flowchart LR
    Caller[Caller] --> Submit([Request decision])
    Caller --> Inspect([Inspect own decision])
    Reviewer[Reviewer] --> Provision([Provision reviewed context])
    Auditor[Auditor] --> Audit([Inspect audit events])
    Researcher[Researcher] --> Compare([Compare frozen policies offline])
    Compare --> Export([Review aggregate results])
```

## 4. Domain classes

```mermaid
classDiagram
    namespace Runtime {
        class ToolDefinition
        class ToolProposal
        class TrustedTaskContext
        class ResourceScope
        class RecipientScope
        class OperationPermission
        class PolicyDefinition
        class PolicyVersion
        class PolicyDecision
        class DecisionReason
        class AuditEvent
    }
    namespace Research {
        class SourceReference
        class EvaluationCase
        class ReferenceDecision
        class EvaluationRun
        class EvaluationResult
    }
    ToolProposal --> ToolDefinition : validated by
    TrustedTaskContext *-- ResourceScope
    TrustedTaskContext *-- RecipientScope
    PolicyDefinition "1" --> "1..*" PolicyVersion
    PolicyVersion *-- OperationPermission
    PolicyDecision --> PolicyVersion
    PolicyDecision --> "0..1" TrustedTaskContext
    PolicyDecision --> DecisionReason
    AuditEvent --> PolicyDecision
    EvaluationCase --> SourceReference
    EvaluationCase --> ToolProposal
    EvaluationCase --> TrustedTaskContext
    ReferenceDecision --> EvaluationCase
    EvaluationRun --> EvaluationResult
    EvaluationResult --> EvaluationCase
```

## 5. Authorisation sequence

```mermaid
sequenceDiagram
    actor Caller
    participant API as FastAPI adapter
    participant Service as AuthorisationService
    participant Engine as Policy domain
    participant Store as DecisionJournal and readers
    Caller->>API: Submit proposal
    API->>API: Authenticate and validate envelope
    API->>Service: Authenticated command
    Service->>Store: Resolve policy snapshot
    Service->>Engine: Prepare proposal
    opt Preparation returns a canonical proposal
        Service->>Engine: Evaluate shared static gates
        opt Context-aware request passes static gates
            Service->>Store: Lookup bound context
            Service->>Engine: Evaluate verified context gates
        end
    end
    opt Evaluation yields a decision
        Service->>Store: Commit decision and audit event
    end
    alt Journal commit succeeds
        Service-->>API: DecisionResponse
        API-->>Caller: 200 ALLOW or DENY
    else Validation or service error
        Service-->>API: Typed error
        API-->>Caller: HTTP error
    end
```

## 6. Static policy activity

```mermaid
flowchart TD
    A[Prepared proposal] --> B{Tool permitted}
    B -->|No| D[DENY TOOL_NOT_PERMITTED]
    B -->|Yes| C{Operation permitted}
    C -->|No| E[DENY OPERATION_NOT_PERMITTED]
    C -->|Yes| F[ALLOW ALLOWED_BY_POLICY]
```

## 7. Context-aware policy activity

```mermaid
flowchart TD
    A[Prepared proposal] --> B{Static gates pass}
    B -->|No| D[Return static DENY]
    B -->|Yes| C{Context present and valid}
    C -->|No| E[DENY with context reason]
    C -->|Yes| F{Purpose, operation and conditions pass}
    F -->|No| G[DENY TASK_SCOPE_VIOLATION]
    F -->|Yes| H{All identities resolved}
    H -->|No| I[DENY IDENTITY_UNRESOLVED]
    H -->|Yes| J{Resource, recipient and destination pass in order}
    J -->|No| K[DENY with first scope reason]
    J -->|Yes| L[ALLOW ALLOWED_BY_POLICY]
```

## 8. Operational database relationships

```mermaid
erDiagram
    policy_definitions ||--o{ policy_versions : owns
    policy_versions ||--o{ policy_rules : contains
    tool_definitions ||--o{ policy_rules : scopes
    trusted_task_contexts ||--o{ context_grants : contains
    policy_versions ||--o{ authorisation_decisions : governs
    trusted_task_contexts o|--o{ authorisation_decisions : informs
    policy_rules o|--o{ authorisation_decisions : explains
    authorisation_decisions ||--|| audit_events : journals
```

## 9. Data flow and trust boundaries

```mermaid
flowchart LR
    subgraph Input[Untrusted input boundary]
        Agent[Agent proposal and tool-derived content]
    end
    subgraph Runtime[Trusted runtime boundary]
        API[Authenticated API and validation]
        Engine[Policy domain]
        Journal[Redacted decision journal]
    end
    subgraph Control[Restricted provisioning boundary]
        Context[Reviewed context and frozen policy]
    end
    subgraph Research[Offline research boundary]
        Raw[Read-only archive] --> Runner[Offline policy runner]
        Runner --> Analyst[Analysis and aggregate export]
        References[Independent reference decisions] --> Analyst
    end
    Agent --> API --> Engine --> Journal
    Context --> Engine
    Context -->|Frozen approved inputs| Runner
```

## 10. Deployment

```mermaid
flowchart LR
    subgraph Host[Local development host]
        Browser[Optional browser dashboard] -->|Loopback HTTP| App[FastAPI process]
        App -->|Local database connection| DB[PostgreSQL 16 Compose service]
        DB --> Volume[Persistent local volume]
        Archive[Ignored archive storage] -->|Read only| Runner[Separate offline Python process]
    end
```
