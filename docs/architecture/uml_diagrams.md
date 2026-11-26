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
    participant Context as Local ContextProvider lease
    participant Store as PostgreSQL journal
    Caller->>API: Submit proposal
    API->>API: Verify bearer and validate JSON
    API->>Service: Authenticated proposal
    Service->>Context: Obtain bound current snapshot
    Service->>Engine: Evaluate shared baseline then context
    Service->>Store: Begin and insert decision and audit
    alt Transaction commits
        Store-->>Service: Commit confirmed
        Service-->>API: DecisionResponse
        API-->>Caller: 200 ALLOW or DENY
    else Persistence failure
        Store-->>Service: Safe AuditError
        Service-->>API: Typed error
        API-->>Caller: 503
    end
    Service->>Context: Release local lease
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

Phase 5B schema. Composite ownership and revision references are detailed in the [database design](database_design.md).

```mermaid
erDiagram
    policy_definitions ||--o{ policy_versions : owns
    policy_versions ||--o{ policy_rules : contains
    tool_definitions ||--o{ policy_rules : scopes
    trusted_task_contexts ||--o{ context_grants : scopes_revision
    policy_versions ||--o{ authorisation_decisions : pins_registry_digest
    trusted_task_contexts o|--o{ authorisation_decisions : binds_owner_and_revision
    policy_rules o|--o{ authorisation_decisions : explains
    authorisation_decisions ||--|| audit_events : requires_event_at_commit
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
        Client[Local HTTP client] -->|Loopback HTTP| App[FastAPI process]
        App -->|Restricted role on loopback 55432| DB[PostgreSQL 16 Compose service]
        Owner[Alembic and local provisioning] -->|Schema owner| DB
        DB --> Volume[Persistent local volume]
        Archive[Ignored archive storage] -->|Read only| Runner[Separate offline Python process]
    end
```
