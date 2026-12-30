"""Generate synthetic INR payments for a closed settlement window."""
import argparse
import csv
import json
import random
from pathlib import Path


def generate(output: Path, count=1000, seed=42):
    if count < 5:
        raise ValueError("At least 5 transactions are required")
    rng = random.Random(seed)
    evidence = output / "evidence"
    labels = output / "evaluation"
    output.mkdir(parents=True, exist_ok=False)
    evidence.mkdir()
    labels.mkdir()
    faults = ("timeout", "unknown", "shortfall", "missing")
    # Fixed regression cases, followed by a seeded workload.
    examples = ("matched", *faults)
    with (
        (evidence / "payments.csv").open("w", newline="") as internal,
        (evidence / "gateway_transactions.csv").open("w", newline="") as gateway,
        (evidence / "settlements.csv").open("w", newline="") as settlements,
        (evidence / "application_logs.jsonl").open("w") as logs,
        (labels / "ground_truth.csv").open("w", newline="") as truth,
    ):
        payments, captures, payouts, answers = [
            csv.writer(f) for f in (internal, gateway, settlements, truth)
        ]
        payments.writerow(["merchant_id", "attempt_id", "gross_paise", "status"])
        captures.writerow(["attempt_id", "capture_id", "gross_paise", "status"])
        payouts.writerow(["capture_id", "net_paise"])
        answers.writerow(["attempt_id", "discrepancy", "diagnosis"])
        for i in range(count):
            if i < len(examples):
                case, merchant, gross = examples[i], "M01", 100_000
            else:
                case = rng.choice(faults) if rng.random() < 0.05 else "matched"
                merchant = f"M{rng.randint(1, 10):02}"
                gross = rng.randint(100, 5000) * 100
            attempt, capture = f"TXN{i+100}", f"CAP{i+100}"
            mismatch = case in ("timeout", "unknown")
            payments.writerow([merchant, attempt, gross, "FAILED" if mismatch else "SUCCESS"])
            captures.writerow([attempt, capture, gross, "CAPTURED"])
            expected = gross - gross * 2 // 100
            if case != "missing":
                payouts.writerow([capture, expected - (1200 if case == "shortfall" else 0)])
            issue, cause = "MATCHED", "NONE"
            if mismatch:
                issue, cause = "STATUS_MISMATCH", "UNKNOWN"
                if case == "timeout":
                    cause = "TIMEOUT_AND_WEBHOOK_ROLLBACK"
                    for seq, msg in enumerate((
                        "Gateway client timed out. Handler wrote FAILED.",
                        "Capture webhook received.",
                        "Webhook update rolled back after database error.",
                    ), 1):
                        logs.write(json.dumps({"id": f"{attempt}-{seq}",
                                               "attempt_id": attempt, "message": msg}) + "\n")
            elif case == "missing":
                issue, cause = "MISSING_SETTLEMENT", "UNKNOWN"
            elif case == "shortfall":
                issue, cause = "AMOUNT_MISMATCH", "UNKNOWN"
            answers.writerow([attempt, issue, cause])
    (evidence / "policy.md").write_text(
        "Synthetic INR batch. All captures are past the settlement deadline. "
        "Fee = 2% of gross, rounded down to whole paise. No other adjustments.\n"
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--count", type=int, default=1000)
    cli.add_argument("--seed", type=int, default=42)
    cli.add_argument("--output", type=Path, default=Path("generated/demo"))
    args = cli.parse_args()
    if args.output.exists() or args.count < 5:
        cli.error("Choose a new output directory and --count >= 5")
    generate(args.output, args.count, args.seed)
    print(f"Generated {args.count} attempts in {args.output}")
