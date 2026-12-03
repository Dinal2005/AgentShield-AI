# Architecture diagrams

Runtime diagrams describe the local implementation. Offline research nodes are explicitly pending. Mermaid flowcharts express system context, use cases, activities and deployment informally. They do not carry formal UML actor, activity-token or deployment metamodel semantics. The [domain model](domain_model.md), [policy design](policy_engine_design.md) and [database specification](database_design.md) define contract details.

## 1. System context

```mermaid
flowchart LR
    Caller[Authenticated caller] -->|Proposes action| Gateway[AgentShield API]
    Gateway -->|Returns decision and optional fictional receipt| Caller
    Reviewer[Authorised reviewer] -->|Provisions reviewed context| Control[Restricted provisioning workflow]
    Control -->|Trusted snapshots| Gateway
    Auditor[Auditor] -->|Reads redacted journal| Gateway
    Archive[Published archive] -->|Read-only source| Offline[Pending offline research harness]
    Researcher[Research team] --> Offline
    Dashboard[React dashboard] -->|Local runtime inspection| Gateway
    Gateway -->|Acknowledged contextual ALLOW| Simulator[Inert receipt generator]
```

## 2. Component architecture

```mermaid
flowchart TD
    UI[React dashboard] --> API[FastAPI adapter]
    API --> Service[AuthorisationService]
    API --> Compare[Auditor-only fictional comparison]
    Compare --> Domain
    Service --> Simulator[Optional post-journal receipt generator]
    Service --> Domain[Validation and policy domain]
    Service --> Local[Process-local identity, context and policy providers]
    Service --> SQL[PostgreSQL DecisionJournal]
    SQL --> DB[PostgreSQL 16]
    DB -.->|Startup context snapshots and policy digest check| Local
    Runner[Pending offline policy runner] -->|Imports| Domain
```

## 3. Use case model

```mermaid
flowchart LR
    Caller[Caller] --> Submit([Request decision])
    Caller --> Inspect([Inspect own decision])
    Reviewer[Reviewer] --> Provision([Provision reviewed context])
    Auditor[Auditor] --> Audit([Inspect audit events])
    Researcher[Researcher] --> Compare([Pending paired comparison])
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
    namespace PendingResearch {
        class SourceReference
        class EvaluationCase
        class ReferenceDecision
        class EvaluationRun
        class EvaluationResult
    }
    %% Persistence and domain names describe logical roles.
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
    participant Sim as Inert simulator
    Caller->>API: Submit proposal
    API->>API: Verify bearer and validate JSON
    API->>Service: Authenticated proposal
    Service->>Context: Obtain bound current snapshot
    Service->>Engine: Evaluate shared baseline then context
    Service->>Store: Begin and insert decision and audit
    alt Transaction commits
        Store-->>Service: Commit confirmed
        opt Enabled enterprise contextual ALLOW
            Service->>Sim: Consume exact proposal continuation once
            Sim-->>Service: Fictional receipt or separate failure
        end
        Service->>Context: Release local lease
        Service-->>API: DecisionResponse
        API-->>Caller: 200 decision and optional simulation status
    else Persistence failure
        Store-->>Service: Safe AuditError
        Service->>Context: Release local lease
        Service-->>API: Typed error
        API-->>Caller: 503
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
    J -->|Yes| S{All applicable sensitivity ceilings pass}
    S -->|No| T[DENY TASK_SCOPE_VIOLATION]
    S -->|Yes| L[ALLOW ALLOWED_BY_POLICY]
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
    subgraph Research[Pending offline research boundary]
        Raw[Read-only archive] --> Runner[Offline policy runner]
        Runner --> Analyst[Analysis and aggregate export]
        References[Independent reference decisions] --> Analyst
    end
    Agent --> API --> Engine --> Journal
    Context --> Engine
    Approved[Pending separate approved research snapshots] -.-> Runner
```

## 10. Deployment

```mermaid
flowchart LR
    subgraph Host[Local development host]
        Browser[Local browser] -->|Loopback 5173| Vite[Vite process]
        Vite -->|Scoped loopback proxy| App[FastAPI process]
        Client[Local API client] -->|Loopback HTTP| App
        App -->|Restricted role on loopback 55432| DB[PostgreSQL 16 Compose service]
        Owner[Alembic and local provisioning] -->|Schema owner| DB
        DB --> Volume[Persistent local volume]
        Archive[Ignored archive storage] -->|Read only| Runner[Pending separate offline Python process]
    end
```

## 11. Proposed research evaluation workflow

Pending approval. The runtime dashboard and journal are separate from this workflow.

```mermaid
flowchart LR
    Archive[Published archive and historical source] --> Eligibility[Eligible proposals and trusted evidence]
    Eligibility --> Split[Freeze development and held-out task groups]
    Split --> Inputs[Freeze canonical inputs and shared baseline]
    Inputs --> Static[Static evaluator]
    Inputs --> Contextual[Context-aware evaluator]
    Eligibility --> Review[Independent reference review]
    Review --> Labels[Restricted reference decisions]
    Static --> Analysis[Paired analysis after predictions]
    Contextual --> Analysis
    Labels --> Analysis
    Analysis --> Report[Approved aggregate reporting]
```


## 12. Trusted context lifecycle

```mermaid
flowchart LR
    Review[Controlled reviewed fixture] --> Snapshot[Immutable context revision and validity window]
    Snapshot --> Load[Startup validation against approved policy and catalogue]
    Load --> Lease[Resolve exact principal task and suite under local lease]
    Lease --> Engine[Check time window and required trusted observations]
    Engine --> Journal[Record decision and audit]
    Journal --> Release[Release lease after acknowledgement and optional receipt]
```

The controlled provider supports process-local lifecycle state. Startup-loaded PostgreSQL snapshots are local to the API process. The simulation path consumes its continuation after journal acknowledgement inside that process.

## 13. Implemented offline preparation

```mermaid
flowchart LR
    ZIP[Published archive and pinned source cache] --> Extract[Parse recorded proposals without executing them]
    Extract --> Screen[Check structural and historical evidence]
    Screen --> Validate[Validate dispositions and reproducibility]
    Validate --> Counts[Versioned non-sensitive aggregates]
    Counts --> Dashboard[Research feasibility view]
```

The implemented preparation flow ends at validated outputs and aggregate evidence. The proposed paired workflow in section 11 remains unexecuted.

Phase 10E reviewed these sources against the runtime, migration and offline modules. Mermaid CLI and a suitable installed project renderer were unavailable, so visual rendering remains unverified.
