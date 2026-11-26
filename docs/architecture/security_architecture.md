# Security architecture

The implemented local controls apply least privilege, complete mediation, fail-safe defaults, separation of duties, defence in depth and data minimisation. See [threat model](../requirements/threat_model.md) and [Saltzer and Schroeder](https://doi.org/10.1109/PROC.1975.9939).

| Boundary | Controls and residual risks |
| --- | --- |
| Caller and agent to API | Authenticate, enforce suite and object permissions, cap request size and validate arguments against reviewed schemas. Legitimate callers can still submit misleading proposals. |
| Tool content to context | Treat tool results and all agent text as untrusted. Only reviewers provision versioned scopes. Principal/task/suite binding prevents context substitution. Wrongly reviewed scope remains possible. |
| Registry and policy publication | Restrict writer role, review and freeze immutable revisions, validate references and configuration digests at publication and load. A compromised owner can still alter configuration. |
| Canonical action to policy | Resolve unambiguous namespaced identities, require every recipient and destination, reject stale context and missing evidence. The model may omit secondary effects. |
| Decision to audit store | Commit both rows together, append-only runtime privileges and redacted metadata. Return no approval when journalling fails. Privileged maintenance remains a trusted function. |
| Offline research to runtime | Keep archive, labels and outcomes out of runtime storage, API and engine input. Publish approved aggregates only. Poor operator separation can still leak held-out information. |

A future enforcement integration must mediate every action and bind any approval to its exact proposal and current verified scope. The implemented gateway issues decisions only. It cannot guarantee upstream or end-to-end attack prevention.

## Phase 4C domain guarantees and service boundary

The domain keeps context evidence separate from proposal input, verifies its declared binding and current validity, and narrows a successful baseline grant. It checks every mapped identity without interpreting body text or accepting arbitrary expressions. Completeness is a reviewed registry assertion. Accurate effects, verified facts and identity namespaces remain dependent on provisioning and historical evidence. Production integration must authenticate callers, resolve current context and facts through controlled channels, enforce revocation and address changes between the decision and any downstream use.

## Phase 4D boundary hardening

Context evaluation requires a typed TrustedContextInput from the separate evidence channel before recursively revalidating it. Policy and registry instances are strictly revalidated at engine construction, including nested configuration fields. See the [security verification report](../evaluation/security_verification.md) for findings, evidence and service responsibilities.

## Phase 5A HTTP demonstration boundary

Controlled local provisioning supplies separate SHA-256 references to high-entropy bearer keys. The store compares digests in constant time and retains no plaintext keys. A matched grant resolves identity through the existing controlled provider. Audit capability comes from provisioning. No caller body or header claim can assign a role or principal. Submission rechecks grant revocation after streaming the body. Revocation of a key after the final check may still race with an in-flight decision.

Request streaming is bounded and raw JSON validation rejects duplicate members and non-finite numbers before the service sees a mapping. Protected retrieval is owner-scoped, and the auditor capability exposes only that principal's bounded audit pages. Cursors are bound to caller, route and filter through a process-local integrity key. Local startup disables access logs and proxy headers. Host restrictions and explicit loopback CORS allowlists are additional transport controls and supply no authentication.

Production deployment still requires HTTPS, external identity management, credential rotation, request timeouts and rate limits, verified reverse proxy behaviour, durable audit and revocation, and distributed coordination. The local application has not been exposed publicly. See the [API specification](api_specification.md).

## Phase 5B persistence boundary

A separate schema owner provisions reviewed snapshots and a restricted local application role. The application can read the required rows and append journal entries. It cannot alter schema or update and delete journal records. Runtime passwords are not embedded in tracked files. Provisioning uses libpq to build a SCRAM verifier before issuing the administrative statement. Restrict database and verifier log access. Repository errors suppress driver diagnostics at the service boundary.

The database enforces decision/audit pairing, outcome consistency and provenance references. It cannot independently establish the authority of provisioned context or authenticate an HTTP caller. SQL retrieval applies owner filtering through the repository, and the shared runtime role is not subject to per-principal database row-level security. The owner remains privileged and the journal is not cryptographically tamper-evident.

## Phase 6 browser boundary

A password input sends a locally provisioned credential as a Bearer header to the tools endpoint. A successful response establishes an in-memory session. Protected requests use cache bypass, reject redirects and inherit a session abort signal. Sign-out or a protected HTTP 401 drops session state, clears the in-memory credential and cancels outstanding browser requests. Cancelled POSTs may already have reached the server.

The development proxy is restricted to the six dashboard routes and a loopback origin. The browser's optional direct origin is likewise restricted to loopback and still requires the backend's explicit CORS permission. Server enforcement controls access and principal ownership. Error details use fixed status and code mappings, with a validated request reference where available. React renders API strings as text.

Loopback HTTP assumes a trusted workstation. Extensions, developer tools or compromised browser code may inspect browser memory or network requests. Browser logout clears local state, and server credential rotation requires reprovisioning. The UI has no production identity, credential recovery or server-side revocation role.
