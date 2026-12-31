import json
from pathlib import Path

from benchmark_kit.cli import main


def test_cli_analyze_k6_baseline_json(capsys) -> None:
    rc = main(["analyze", "--preset", "k6-baseline", "--json"])
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == "PASS"
    assert payload["summary"]["requests_per_second"] == 125.05
    assert payload["summary"]["latency"]["p95_ms"] == 155.29


def test_cli_gate_fails_on_breached_budget(tmp_path: Path, capsys) -> None:
    sample_file = tmp_path / "samples.json"
    sample_file.write_text(
        json.dumps(
            {
                "target_label": "ci-regression",
                "duration_seconds": 1.0,
                "samples": [
                    {"endpoint": "/health", "status_code": 500, "latency_ms": 420.0}
                    for _ in range(25)
                ],
            }
        ),
        encoding="utf-8",
    )
    rc = main(["gate", "--input", str(sample_file), "--max-p95-ms", "250", "--max-error-rate", "0.01"])
    assert rc == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["status"] == "FAIL"
