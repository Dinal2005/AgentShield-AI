# Optional dashboard

Proposed presentation only. A navigation rail on wide screens collapses to an accessible menu on narrow screens. A primary heading and state summary lead each page, with details and filters below.

| View | Component responsibility and data |
| --- | --- |
| Overview | Link to system status and recent authorised decision summaries. Use health and permitted decision details provided by the demonstration flow. |
| Authorisation demonstration | Submit synthetic proposals for a provisioned demonstration task through POST authorisations. Clearly show validation errors separately from DENY outcomes. |
| Policy comparison | Display active policy versions from GET policies and the two returned decisions for the same synthetic input. |
| Decision history | Store a bounded session list of decision IDs and fetch individual decisions with GET decisions. |
| Audit records | Auditor-only paginated list from GET audit-events. |
| Evaluation results | Read an approved local aggregate export. Show an empty state when none is available. |
| System information | Display GET health status and supported registry details from GET tools. |

Use readable role and status labels beyond colour, visible focus, keyboard operation and live announcements for result changes. Use responsive cards or horizontally scrollable labelled tables, preserve heading order and expose loading, error, retry and empty states. Keep runtime and research operational without a frontend.
