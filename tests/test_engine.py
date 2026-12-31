from pathlib import Path

from benchmark_kit.analyzer import (
    PRODUCTION_K6_BASELINE,
    PRODUCTION_LOCUST_BASELINE,
    BenchmarkAnalyzer,
    compute_percentile,
)
from benchmark_kit.schemas import ErrorBudgetPolicy, GateStatus, RequestSample


def test_percentile_math_accuracy() -> None:
    vals = [10.0, 20.0, 30.0, 40.0, 50.0]
    assert compute_percentile(vals, 50.0) == 30.0
    assert compute_percentile(vals, 95.0) == 48.0


def test_production_k6_and_locust_baselines_pass_gate() -> None:
    analyzer = BenchmarkAnalyzer()
    policy = ErrorBudgetPolicy(max_p95_ms=250.0, max_p99_ms=500.0, max_error_rate=0.01, min_rps=20.0)

    k6_gate = analyzer.evaluate_gate(PRODUCTION_K6_BASELINE, policy)
    locust_gate = analyzer.evaluate_gate(PRODUCTION_LOCUST_BASELINE, policy)

    assert k6_gate.status is GateStatus.PASS
    assert k6_gate.error_budget_burn_ratio == 0.0
    assert locust_gate.status is GateStatus.PASS
    assert locust_gate.summary.requests_per_second == 44.15


def test_error_budget_exhaustion_triggers_fail() -> None:
    analyzer = BenchmarkAnalyzer()
    samples = [
        RequestSample(endpoint="/api/query", status_code=200, latency_ms=110.0)
        for _ in range(95)
    ] + [
        RequestSample(endpoint="/api/query", status_code=503, latency_ms=480.0)
        for _ in range(5)
    ]
    summary = analyzer.summarize_samples(samples, duration_seconds=2.0, target_label="stress-run")
    decision = analyzer.evaluate_gate(summary, ErrorBudgetPolicy(max_p95_ms=250.0, max_error_rate=0.01, min_rps=20.0))

    assert decision.status is GateStatus.FAIL
    assert decision.error_budget_burn_ratio == 5.0
    assert any("Error rate" in v for v in decision.violations)

    by_ep = analyzer.summarize_by_endpoint(samples)
    assert by_ep["/api/query"]["count"] == 100.0


def test_k6_and_locust_scripts_exist_and_have_thresholds() -> None:
    root = Path(__file__).resolve().parent.parent
    k6_text = (root / "scripts" / "k6_load_test.js").read_text(encoding="utf-8")
    locust_text = (root / "scripts" / "locustfile.py").read_text(encoding="utf-8")

    assert "thresholds" in k6_text and "p(95)<250" in k6_text
    assert "HttpUser" in locust_text and "/health" in locust_text
