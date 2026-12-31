"""Command-Line Interface (CLI) for load-benchmark analysis and CI error-budget release gates."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import List, Optional

from benchmark_kit.analyzer import (
    PRODUCTION_K6_BASELINE,
    PRODUCTION_LOCUST_BASELINE,
    BenchmarkAnalyzer,
)
from benchmark_kit.schemas import ErrorBudgetPolicy, GateStatus, RequestSample


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="benchmark-kit",
        description="Analyze load-test telemetry and enforce Service Level Objective (SLO) error-budget CI gates.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    an_p = sub.add_parser("analyze", help="Evaluate verified production k6 or Locust baseline presets.")
    an_p.add_argument("--preset", choices=["k6-baseline", "locust-baseline"], default="k6-baseline")
    an_p.add_argument("--max-p95-ms", type=float, default=250.0)
    an_p.add_argument("--max-p99-ms", type=float, default=500.0)
    an_p.add_argument("--max-error-rate", type=float, default=0.01)
    an_p.add_argument("--min-rps", type=float, default=20.0)
    an_p.add_argument("--json", action="store_true", dest="as_json")

    gate_p = sub.add_parser("gate", help="Run CI release gate on a JSON file of raw request samples.")
    gate_p.add_argument("--input", required=True, help="Path to JSON file containing samples and duration_seconds.")
    gate_p.add_argument("--max-p95-ms", type=float, default=250.0)
    gate_p.add_argument("--max-p99-ms", type=float, default=500.0)
    gate_p.add_argument("--max-error-rate", type=float, default=0.01)
    gate_p.add_argument("--min-rps", type=float, default=10.0)

    args = parser.parse_args(argv)
    analyzer = BenchmarkAnalyzer()

    if args.command == "analyze":
        summary = PRODUCTION_K6_BASELINE if args.preset == "k6-baseline" else PRODUCTION_LOCUST_BASELINE
        policy = ErrorBudgetPolicy(
            max_p95_ms=args.max_p95_ms,
            max_p99_ms=args.max_p99_ms,
            max_error_rate=args.max_error_rate,
            min_rps=args.min_rps,
        )
        decision = analyzer.evaluate_gate(summary, policy)
        if args.as_json:
            print(json.dumps(asdict(decision), indent=2))
        else:
            print(
                f"Gate={decision.status.value} | RPS={summary.requests_per_second:.2f} | "
                f"p50={summary.latency.p50_ms:.2f}ms | p95={summary.latency.p95_ms:.2f}ms | "
                f"p99={summary.latency.p99_ms:.2f}ms | err={summary.error_rate:.2%}"
            )
        return 0 if decision.status is not GateStatus.FAIL else 1

    if args.command == "gate":
        raw = json.loads(Path(args.input).read_text(encoding="utf-8"))
        samples = [
            RequestSample(
                endpoint=item["endpoint"],
                status_code=int(item["status_code"]),
                latency_ms=float(item["latency_ms"]),
                timestamp_s=float(item.get("timestamp_s", 0.0)),
            )
            for item in raw["samples"]
        ]
        summary = analyzer.summarize_samples(
            samples=samples,
            duration_seconds=float(raw["duration_seconds"]),
            target_label=str(raw.get("target_label", "ci-run")),
        )
        policy = ErrorBudgetPolicy(
            max_p95_ms=args.max_p95_ms,
            max_p99_ms=args.max_p99_ms,
            max_error_rate=args.max_error_rate,
            min_rps=args.min_rps,
        )
        decision = analyzer.evaluate_gate(summary, policy)
        print(json.dumps(asdict(decision), indent=2))
        return 0 if decision.status is not GateStatus.FAIL else 1

    return 2


if __name__ == "__main__":
    sys.exit(main())
