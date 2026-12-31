"""Reproducible k6 / Locust load-benchmarking harness and SLO error-budget CI release gate."""

from benchmark_kit.analyzer import (
    PRODUCTION_K6_BASELINE,
    PRODUCTION_LOCUST_BASELINE,
    BenchmarkAnalyzer,
    compute_percentile,
)
from benchmark_kit.schemas import (
    BenchmarkSummary,
    ErrorBudgetPolicy,
    GateDecision,
    GateStatus,
    LatencyPercentiles,
    RequestSample,
    ToolSource,
)

__version__ = "0.1.0"

__all__ = [
    "BenchmarkAnalyzer",
    "BenchmarkSummary",
    "ErrorBudgetPolicy",
    "GateDecision",
    "GateStatus",
    "LatencyPercentiles",
    "PRODUCTION_K6_BASELINE",
    "PRODUCTION_LOCUST_BASELINE",
    "RequestSample",
    "ToolSource",
    "__version__",
    "compute_percentile",
]
