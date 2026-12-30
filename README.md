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

## Run the simulator

From the repository root with Python 3.10+ (standard library only):

```sh
python3 -m unittest discover -s tests -v
python3 simulator/generate.py --count 1000 --seed 42 --output generated/demo
```

Use a new output directory on each run. All amounts are INR paise. This closed batch assumes one capture per attempt, a 2% fee and no refunds. Join payments to gateway records on attempt_id, then settlements on capture_id.

| Attempt | Expected observation |
|---|---|
| TXN100 | Matched |
| TXN101 | Internal failure despite capture. Logs show a timeout and a rolled-back webhook update. |
| TXN102 | Same mismatch with no logs. A diagnosis must remain unknown. |
| TXN103 | ₹12 shortfall |
| TXN104 | Missing settlement past deadline |

The first five rows are fixed. Remaining attempts have a 5% chance of one discrepancy. Only pass tenant-filtered evidence to the future investigator. Keep evaluation/ground_truth.csv outside its workspace. Folder separation alone does not enforce access control.

## Working on the project

Follow [AGENTS.md](AGENTS.md) for milestone scope and engineering rules. Use synthetic data only. Paid services, paid LLM APIs, and cloud provisioning are outside the current scope.
