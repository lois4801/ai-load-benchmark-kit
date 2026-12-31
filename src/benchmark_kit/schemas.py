"""Typed schemas for load-benchmark telemetry and error-budget release gates."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


class ToolSource(str, Enum):
    """Supported load-generator sources."""

    K6 = "k6"
    LOCUST = "locust"
    RAW_SAMPLES = "raw_samples"


class GateStatus(str, Enum):
    """Deterministic Continuous Integration (CI) release-gate status."""

    PASS = "PASS"
    WARN = "WARN"
    FAIL = "FAIL"


@dataclass(frozen=True)
class RequestSample:
    """Single HTTP request latency and outcome sample."""

    endpoint: str
    status_code: int
    latency_ms: float
    timestamp_s: float = 0.0

    def __post_init__(self) -> None:
        if not self.endpoint.strip():
            raise ValueError("endpoint must be non-empty.")
        if self.status_code < 100 or self.status_code > 599:
            raise ValueError("status_code must be a valid HTTP status code (100-599).")
        if self.latency_ms < 0.0:
            raise ValueError("latency_ms must be non-negative.")

    @property
    def is_error(self) -> bool:
        """Treat 4xx/5xx responses as request errors for availability tracking."""
        return self.status_code >= 400


@dataclass(frozen=True)
class LatencyPercentiles:
    """Key latency percentiles in milliseconds."""

    p50_ms: float
    p95_ms: float
    p99_ms: float
    min_ms: float
    max_ms: float
    mean_ms: float


@dataclass(frozen=True)
class ErrorBudgetPolicy:
    """Service Level Objective (SLO) thresholds enforced by the release gate."""

    max_p95_ms: float = 250.0
    max_p99_ms: float = 500.0
    max_error_rate: float = 0.01
    min_rps: float = 20.0
    warn_fraction: float = 0.85

    def __post_init__(self) -> None:
        if self.max_p95_ms <= 0.0 or self.max_p99_ms <= 0.0:
            raise ValueError("Latency thresholds must be positive.")
        if self.max_p99_ms < self.max_p95_ms:
            raise ValueError("max_p99_ms must be >= max_p95_ms.")
        if not (0.0 <= self.max_error_rate <= 1.0):
            raise ValueError("max_error_rate must be between 0.0 and 1.0.")
        if self.min_rps < 0.0:
            raise ValueError("min_rps must be non-negative.")


@dataclass(frozen=True)
class BenchmarkSummary:
    """Aggregated load-test summary across a benchmark run."""

    source: ToolSource
    target_label: str
    total_requests: int
    duration_seconds: float
    requests_per_second: float
    error_count: int
    error_rate: float
    latency: LatencyPercentiles
    metadata: Dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class GateDecision:
    """Pass/warn/fail decision produced by evaluating a summary against an ErrorBudgetPolicy."""

    status: GateStatus
    summary: BenchmarkSummary
    policy: ErrorBudgetPolicy
    error_budget_burn_ratio: float
    violations: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
