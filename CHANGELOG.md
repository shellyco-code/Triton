# Changelog

Notable changes. Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [1.3.0] - 2026-12-07

### Added
- iOS workflow: builds the companion app and runs its unit tests on a macOS runner.
- API contract test: the iOS tests decode a `/incidents` fixture generated from the real serializer,
  and `tests/test_api_contract.py` fails if the API's shape drifts from it.
- `flaky` chaos scenario: a worker that loses its queue connection during a two-minute failover.
  It's the transient case where a restart is the right call, so the demo now covers the approval flow.

### Changed
- Dashboard redesigned as a single incident table with expandable rows instead of summary tiles
  and cards. It uses system fonts only, so it no longer loads anything from Google Fonts (useful
  when it runs inside a cluster without internet access). "Needs a human" is now "Manual fix".

### Fixed
- The iOS app didn't compile with current Xcode: the list view built its `@MainActor` view model in
  a default argument. Found by the new iOS build.

### Docs
- Demo GIF and screenshot recorded on a kind cluster, including a real approved restart.
- The quickstart no longer claims the chaos crash loop gets a restart proposal (it fails on every
  start, and the agent correctly marks it as a manual fix).

## [1.2.0] - 2026-12-07

### Changed
- Default model is now `openai/gpt-oss-120b` (Groq retired `llama-3.3-70b-versatile`).
- Clearer restart vs. manual-fix criteria in the system prompt (eval action accuracy 83% -> 100%).
- Dependencies updated: fastapi 0.162, kubernetes client 37, pydantic 2.14, sqlalchemy 2.0.58,
  uvicorn 0.54, pytest 9, ruff 0.17. CI actions bumped to their current major versions.
- README: added motivation, a demo section and an honest limitations list.

### Fixed
- Malformed tool calls rejected by the provider (HTTP 400 `tool_use_failed`) no longer abort the
  triage; the error is fed back to the model and the turn is retried.
- Eval harness waits out rate limits instead of scoring them as failures, and no longer prints
  provider error bodies.

## [1.1.0] - 2026-11-25

### Fixed
- Auto-remediation crashed on every restart (`Diagnosis` had no relationship to `Incident`).
- `/remediate` reported success even when nothing ran.
- The agent loop had no turn limit and crashed on tool errors.
- The poller blocked the event loop; timestamps lost their timezone in SQLite.

### Added
- Safety rails: tools scoped to the incident pod, target pinning, protected namespaces,
  controller check, per-workload restart rate limit, opt-in auto-remediation, API token.
- Eval harness with six recorded scenarios, including a prompt-injection case.
- Prometheus metrics, `/status` and `/stats`, per-incident latency and token usage, webhook alerts.
- New dashboard (status bar, filters, investigation timeline, dark mode, mobile layout).
- Test suite, CI, Dockerfile, Kubernetes manifests with least-privilege RBAC.
- iOS companion app is buildable (XcodeGen project).

## [1.0.0]

First version: detection, Groq tool-calling agent, SQLite history, dashboard, chaos scripts.
