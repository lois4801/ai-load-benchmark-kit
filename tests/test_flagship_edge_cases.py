import pytest

from benchmark_kit.analyzer import (
    PRODUCTION_K6_BASELINE,
    PRODUCTION_LOCUST_BASELINE,
    BenchmarkAnalyzer,
    compute_percentile,
)
from benchmark_kit.cli import main as cli_main
from benchmark_kit.schemas import ErrorBudgetPolicy, GateStatus, RequestSample


def test_percentile_boundary_0_and_100():
    vals = [5.0, 15.0, 25.0, 35.0]
    assert compute_percentile(vals, 0.0) == 5.0
    assert compute_percentile(vals, 100.0) == 35.0


def test_percentile_single_element():
    assert compute_percentile([42.0], 50.0) == 42.0
    assert compute_percentile([42.0], 99.0) == 42.0


def test_percentile_empty_raises():
    with pytest.raises(ValueError):
        compute_percentile([], 50.0)


def test_summarize_samples_empty_raises():
    analyzer = BenchmarkAnalyzer()
    with pytest.raises(ValueError):
        analyzer.summarize_samples([], duration_seconds=1.0, target_label="empty")


def test_summarize_samples_zero_duration_raises():
    analyzer = BenchmarkAnalyzer()
    with pytest.raises(ValueError):
        analyzer.summarize_samples([RequestSample("/a", 200, 10.0)], duration_seconds=0.0, target_label="zero")


def test_summarize_by_endpoint_separates_routes():
    analyzer = BenchmarkAnalyzer()
    samples = [
        RequestSample("/health", 200, 5.0),
        RequestSample("/health", 200, 7.0),
        RequestSample("/infer", 200, 120.0),
        RequestSample("/infer", 500, 350.0),
    ]
    by_ep = analyzer.summarize_by_endpoint(samples)
    assert set(by_ep.keys()) == {"/health", "/infer"}
    assert by_ep["/health"]["error_rate"] == 0.0
    assert by_ep["/infer"]["error_rate"] == 0.5


def test_gate_fails_on_p95_violation():
    analyzer = BenchmarkAnalyzer()
    samples = [RequestSample("/api", 200, 400.0) for _ in range(25)]
    summary = analyzer.summarize_samples(samples, duration_seconds=1.0, target_label="slow")
    dec = analyzer.evaluate_gate(summary, ErrorBudgetPolicy(max_p95_ms=200.0, max_p99_ms=600.0, max_error_rate=0.05, min_rps=10.0))
    assert dec.status is GateStatus.FAIL
    assert any("p95" in v.lower() for v in dec.violations)


def test_gate_fails_on_p99_violation():
    analyzer = BenchmarkAnalyzer()
    samples = [RequestSample("/api", 200, 50.0) for _ in range(98)] + [RequestSample("/api", 200, 900.0) for _ in range(2)]
    summary = analyzer.summarize_samples(samples, duration_seconds=2.0, target_label="tail")
    dec = analyzer.evaluate_gate(summary, ErrorBudgetPolicy(max_p95_ms=250.0, max_p99_ms=400.0, max_error_rate=0.05, min_rps=10.0))
    assert dec.status is GateStatus.FAIL
    assert any("p99" in v.lower() for v in dec.violations)


def test_gate_fails_on_low_throughput():
    analyzer = BenchmarkAnalyzer()
    samples = [RequestSample("/api", 200, 20.0) for _ in range(5)]
    summary = analyzer.summarize_samples(samples, duration_seconds=10.0, target_label="low-rps")
    dec = analyzer.evaluate_gate(summary, ErrorBudgetPolicy(max_p95_ms=200.0, max_p99_ms=400.0, max_error_rate=0.05, min_rps=10.0))
    assert dec.status is GateStatus.FAIL


def test_request_sample_is_error_classification():
    assert RequestSample("/ok", 200, 10.0).is_error is False
    assert RequestSample("/created", 201, 10.0).is_error is False
    assert RequestSample("/bad", 400, 10.0).is_error is True
    assert RequestSample("/err", 502, 10.0).is_error is True


def test_baselines_have_zero_errors_and_positive_rps():
    assert PRODUCTION_K6_BASELINE.requests_per_second > 0
    assert PRODUCTION_LOCUST_BASELINE.requests_per_second > 0
    assert PRODUCTION_K6_BASELINE.error_rate == 0.0


def test_gate_pass_under_budget_with_headroom():
    analyzer = BenchmarkAnalyzer()
    samples = [RequestSample("/api", 200, 50.0) for _ in range(30)]
    summary = analyzer.summarize_samples(samples, duration_seconds=1.0, target_label="headroom")
    dec = analyzer.evaluate_gate(summary, ErrorBudgetPolicy(max_p95_ms=200.0, max_p99_ms=400.0, max_error_rate=0.01, min_rps=20.0))
    assert dec.status is GateStatus.PASS


def test_cli_gate_command_runs_cleanly(capsys):
    rc = cli_main(["analyze", "--preset", "k6-baseline", "--json"])
    assert rc == 0
    assert len(capsys.readouterr().out.strip()) > 0
