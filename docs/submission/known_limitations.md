# Known limitations

- Local-only demonstrator. Tested on Apple Silicon macOS with Python 3.11, PostgreSQL 16 and Chrome. Cross-platform reproducibility, full accessibility conformance and production deployment remain unverified.
- Bearer identities, revocation and context leases are process-local. An eight-hour credential validity window starts at API startup. Fictional persisted context windows are fixed at provisioning. Running provisioning again retains those windows.
- Simulation receipts are inert, non-durable and local to a request continuation. Commit acknowledgement gates the receipt. An ambiguous database acknowledgement withholds it. HTTP retry can create a new decision and receipt. Existing decision lookup cannot retrieve execution receipts.
- Resource sensitivity is enforced for the reviewed DOC-04 purpose. Destination and verified-condition evidence comes from a separate test harness.
- The audit feed is scoped to the auditor's own principal and lists events by sequence. Check subsequent pages for newer decisions.
- AgentDojo's published traces yielded zero verified eligible proposals within the reviewed evidence. Comparative effectiveness and controlled timing remain unverified. The feasibility-focused alternative remains provisional. Research Gates B–G remain open.
- Mermaid sources were reviewed. No suitable local renderer was available in Phase 10E.
