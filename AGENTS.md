# AgentShield AI development instructions

## Phase control

Read PROJECT_STATUS.md and the relevant requirements before changing the repository. Keep work within the current phase and obtain explicit user approval before moving to another phase. Record actual dates, material decisions and verification outcomes in the development logs. Obtain explicit authorisation before committing or pushing.

## Python and architecture

- Target Python 3.11 and follow PEP 8. Use type hints for function signatures and public interfaces and clear names for classes, functions and variables.
- Keep policy evaluation, API validation, persistence and offline evaluation in separate modules with clear interfaces. Reuse existing code and add only necessary dependencies.
- Write meaningful docstrings for modules and public interfaces. Explain non-obvious policy choices and invariants in comments. Use short section-style comments where they help navigate a substantial module.
- Validate proposed actions at the boundary. Source trusted context from an explicitly trusted channel. Keep authorisation decisions independent of external tool execution.
- Use environment-based configuration and local ignored files or a secret store. Never hardcode credentials or include them in examples or logs.

## Tests and traceability

- Use pytest for deterministic unit and integration tests when implementation begins. Cover decision rules, trust boundaries, invalid input and relevant regressions. Use local fixtures and isolated services.
- Link design decisions, implementation changes and test evidence to requirement IDs. Record test commands and outcomes, including skipped checks and their reasons.

## Research integrity

- Use existing published secondary material only. Preserve citation, artifact version, source identifiers, applicable permissions and transformation history.
- Record policy and code versions, environment details, selection criteria and assumptions for reproducibility once the methodology is approved.
- Do not generate research datasets or LLM conversations, run prompt-injection attacks, automatically execute external tool actions, or interact with live external tool services.
- Keep confidential university documents outside Git. Record research unknowns as pending review and never fabricate data, results or citations.
