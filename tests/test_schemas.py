import pytest

from benchmark_kit.schemas import ErrorBudgetPolicy, RequestSample


def test_request_sample_validation_and_error_flag() -> None:
    ok = RequestSample(endpoint="/health", status_code=200, latency_ms=42.5)
    err = RequestSample(endpoint="/api/query", status_code=503, latency_ms=310.0)
    assert not ok.is_error
    assert err.is_error

    with pytest.raises(ValueError, match="latency_ms"):
        RequestSample(endpoint="/health", status_code=200, latency_ms=-1.0)


def test_error_budget_policy_bounds() -> None:
    policy = ErrorBudgetPolicy(max_p95_ms=200.0, max_p99_ms=400.0, max_error_rate=0.005)
    assert policy.max_p95_ms == 200.0

    with pytest.raises(ValueError, match="max_p99_ms must be >="):
        ErrorBudgetPolicy(max_p95_ms=300.0, max_p99_ms=200.0)
