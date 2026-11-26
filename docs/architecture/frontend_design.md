# Dashboard design

Implemented on 26 November 2026 in Phase 6. The dashboard is a separate browser client of the existing local FastAPI service. It keeps gateway policy evaluation, persistence and offline research outside the browser.

| Page | Implementation and data scope |
| --- | --- |
| Overview | Live readiness, demonstration registry metadata from sign-in, up to 50 recent session submissions, ALLOW and DENY counts, mean engine duration and up to three accessible audit events from the first API page |
| Authorisation Playground | The registered synthetic `demo/read_document` form, document identifier, task UUID, JSON preview, reset and gateway decision. The backend selects the operational policy and trusted task context. |
| Decision History | Principal-scoped UUID lookup, session submissions, a shareable local route with the opaque decision UUID and a clipboard control |
| Audit Logs | Up to eight events per page for the authenticated auditor's principal. The browser passes the opaque cursor verbatim and retrieves redacted decision detail through the same ownership check. |
| Policy Comparison | Educational comparison and a fictional scope example. Version metadata uses the auditor endpoint. |
| Research Evaluation | Pending state with planned metric groups. The page has no results import or calculation. |
| System Information | Runtime readiness and separate documentation about architecture and storage. The readiness schema does not report the active storage mode. |

`src/App.tsx` owns session and hash navigation. `src/operations.tsx` and `src/information.tsx` contain the page features. `src/ui.tsx` supplies cancellable loading, error and decision components. `src/api/` owns the typed contract and transport. `src/style.css` defines the theme and responsive behaviour, and `public/shield.svg` holds the original local brand asset. `tests/` contains synthetic Playwright fixtures.

The dark navy theme uses tokenised surfaces, blue controls, restrained red and green states, a system type stack and monospace identifiers. Text and icons identify decision outcomes. The navigation rail becomes a keyboard-operable menu on narrow screens. Forms use visible labels and feedback, route changes focus the main landmark, and bounded table regions can scroll horizontally. There is no motion-dependent interaction.

Follow the [demonstration guide](../development/frontend_demo.md) for local startup, exact versions and verification. The current accessibility evidence covers selected WCAG 2.2 AA principles. A full screen-reader, display zoom and contrast audit remains open.
