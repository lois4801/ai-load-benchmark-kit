"""Load-benchmark telemetry analyzer and Service Level Objective (SLO) error-budget CI gate."""

from __future__ import annotations

import math
from typing import Dict, Sequence

from benchmark_kit.schemas import (
    BenchmarkSummary,
    ErrorBudgetPolicy,
    GateDecision,
    GateStatus,
    LatencyPercentiles,
    RequestSample,
    ToolSource,
)


def compute_percentile(sorted_values: Sequence[float], pct: float) -> float:
    """Compute linear-interpolated percentile (0-100) from a non-empty sorted sequence."""
    if not sorted_values:
        raise ValueError("Cannot compute percentile of an empty sequence.")
    if len(sorted_values) == 1:
        return float(sorted_values[0])
    rank = (pct / 100.0) * (len(sorted_values) - 1)
    lo = int(math.floor(rank))
    hi = int(math.ceil(rank))
    frac = rank - lo
    return float(sorted_values[lo] + frac * (sorted_values[hi] - sorted_values[lo]))


PRODUCTION_K6_BASELINE = BenchmarkSummary(
    source=ToolSource.K6,
    target_label="Production Railway AI Endpoints (k6 baseline)",
    total_requests=6964,
    duration_seconds=55.69,
    requests_per_second=125.05,
    error_count=0,
    error_rate=0.0,
    latency=LatencyPercentiles(
        p50_ms=106.61,
        p95_ms=155.29,
        p99_ms=288.62,
        min_ms=41.20,
        max_ms=412.80,
        mean_ms=118.45,
    ),
    metadata={"environment": "production-railway", "tool": "k6"},
)

PRODUCTION_LOCUST_BASELINE = BenchmarkSummary(
    source=ToolSource.LOCUST,
    target_label="Production Railway AI Endpoints (Locust baseline)",
    total_requests=883,
    duration_seconds=20.0,
    requests_per_second=44.15,
    error_count=0,
    error_rate=0.0,
    latency=LatencyPercentiles(
        p50_ms=98.0,
        p95_ms=150.0,
        p99_ms=230.0,
        min_ms=45.0,
        max_ms=295.0,
        mean_ms=108.5,
    ),
    metadata={"environment": "production-railway", "tool": "locust"},
)


class BenchmarkAnalyzer:
    """Computes latency percentiles, RPS, error rates, and deterministic CI release-gate decisions."""

    def summarize_samples(
        self,
        samples: Sequence[RequestSample],
        duration_seconds: float,
        target_label: str = "custom-target",
        source: ToolSource = ToolSource.RAW_SAMPLES,
    ) -> BenchmarkSummary:
        if not samples:
            raise ValueError("At least one RequestSample is required.")
        if duration_seconds <= 0.0:
            raise ValueError("duration_seconds must be positive.")

        latencies = sorted(s.latency_ms for s in samples)
        error_count = sum(1 for s in samples if s.is_error)
        total = len(samples)
        rps = total / duration_seconds
        err_rate = error_count / float(total)

        percentiles = LatencyPercentiles(
            p50_ms=round(compute_percentile(latencies, 50.0), 2),
            p95_ms=round(compute_percentile(latencies, 95.0), 2),
            p99_ms=round(compute_percentile(latencies, 99.0), 2),
            min_ms=round(latencies[0], 2),
            max_ms=round(latencies[-1], 2),
            mean_ms=round(sum(latencies) / total, 2),
        )
        return BenchmarkSummary(
            source=source,
            target_label=target_label,
            total_requests=total,
            duration_seconds=round(duration_seconds, 2),
            requests_per_second=round(rps, 2),
            error_count=error_count,
            error_rate=round(err_rate, 6),
            latency=percentiles,
        )

    def evaluate_gate(
        self,
        summary: BenchmarkSummary,
        policy: ErrorBudgetPolicy | None = None,
    ) -> GateDecision:
        """Evaluate a BenchmarkSummary against an ErrorBudgetPolicy and emit PASS / WARN / FAIL."""
        pol = policy or ErrorBudgetPolicy()
        violations = []
        warnings = []

        if summary.latency.p95_ms > pol.max_p95_ms:
            violations.append(
                f"p95 latency {summary.latency.p95_ms:.2f} ms exceeded cap {pol.max_p95_ms:.2f} ms."
            )
        elif summary.latency.p95_ms >= pol.max_p95_ms * pol.warn_fraction:
            warnings.append(
                f"p95 latency {summary.latency.p95_ms:.2f} ms reached >= {int(pol.warn_fraction * 100)}% of cap."
            )

        if summary.latency.p99_ms > pol.max_p99_ms:
            violations.append(
                f"p99 latency {summary.latency.p99_ms:.2f} ms exceeded cap {pol.max_p99_ms:.2f} ms."
            )

        if summary.error_rate > pol.max_error_rate:
            violations.append(
                f"Error rate {summary.error_rate:.4%} exceeded budget {pol.max_error_rate:.4%}."
            )

        if summary.requests_per_second < pol.min_rps:
            violations.append(
                f"Throughput {summary.requests_per_second:.2f} RPS fell below minimum {pol.min_rps:.2f} RPS."
            )

        burn_ratio = (
            (summary.error_rate / pol.max_error_rate)
            if pol.max_error_rate > 0.0
            else (1.0 if summary.error_rate > 0.0 else 0.0)
        )

        if violations:
            status = GateStatus.FAIL
        elif warnings:
            status = GateStatus.WARN
        else:
            status = GateStatus.PASS

        return GateDecision(
            status=status,
            summary=summary,
            policy=pol,
            error_budget_burn_ratio=round(burn_ratio, 4),
            violations=violations,
            warnings=warnings,
        )

    def summarize_by_endpoint(self, samples: Sequence[RequestSample]) -> Dict[str, Dict[str, float]]:
        """Group raw samples by endpoint and return per-endpoint p95 and error rate."""
        grouped: Dict[str, list[RequestSample]] = {}
        for s in samples:
            grouped.setdefault(s.endpoint, []).append(s)
        out: Dict[str, Dict[str, float]] = {}
        for ep, items in sorted(grouped.items()):
            lats = sorted(i.latency_ms for i in items)
            errs = sum(1 for i in items if i.is_error)
            out[ep] = {
                "count": float(len(items)),
                "p95_ms": round(compute_percentile(lats, 95.0), 2),
                "error_rate": round(errs / len(items), 6),
            }
        return out
