# LedgerPilot

LedgerPilot is a learning project for building an AI-powered payment reconciliation and investigation platform. It is aimed at backend and AI engineering skills at the SDE-2 level.

The planned platform will use synthetic payments to explore how reconciliation identifies differences and how an AI agent can help investigate them. Java will power backend services; Python will power AI components. The project will proceed one milestone at a time.

## Project layout

| Directory | Intended purpose |
| --- | --- |
| `simulator/` | Generate synthetic payment data. |
| `backend/` | Java services for reconciliation and investigations. |
| `agent-runtime/` | Python AI and investigation components. |
| `infrastructure/` | Local infrastructure configuration, when needed. |
| `docs/` | Design notes and learning material. |
| `tests/` | Cross-component tests when functionality is introduced. |

## Current milestone

Phase 1 establishes the repository structure and project guidance only. No business logic or services are implemented yet. See [PROGRESS.md](PROGRESS.md) for the environment check and next steps.

## Working on the project

Follow [AGENTS.md](AGENTS.md) for milestone scope and engineering rules. Use synthetic data only. Paid services, paid LLM APIs, and cloud provisioning are outside the current scope.
