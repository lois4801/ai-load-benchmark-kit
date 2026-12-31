<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
  <img src="assets/hero-light.svg" alt="ai-load-benchmark-kit — Production AI Load Benchmarking and SLO Error-Budget CI Gate" width="1000">
</picture>

<br/>

[![CI](https://github.com/lois4801/ai-load-benchmark-kit/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/ai-load-benchmark-kit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-C2410C?style=flat-square)
![Load Tools](https://img.shields.io/badge/harness-k6%20%2B%20Locust-0891B2?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)
[![Live Gateway](https://img.shields.io/badge/Live%20Service-AI%20Gateway-0891B2?style=flat-square)](https://jay-lois-ai-gateway-production.up.railway.app/health)

<p>A reproducible <strong>k6 and Locust load-benchmarking harness</strong> paired with a deterministic Python <strong>Service Level Objective (SLO) error-budget Continuous Integration (CI) release gate</strong> for production Artificial Intelligence (AI) microservices.</p>

</div>

<img src="assets/divider.svg" alt="" width="100%">

> [!TIP]
> **Recruiter quick check:** inspect the 4 scoped [Merged Pull Requests](https://github.com/lois4801/ai-load-benchmark-kit/pulls?q=is%3Apr+is%3Amerged), review real `scripts/k6_load_test.js` and `scripts/locustfile.py` harnesses, and verify the live **[AI Gateway](https://jay-lois-ai-gateway-production.up.railway.app/health)** endpoint.

> [!IMPORTANT]
> **Verified Production Baselines:** Benchmarks measured directly against live production Railway endpoints achieved **`k6`: 6,964 requests, 125.05 Requests Per Second (RPS), p50 106.61 ms, p95 155.29 ms, p99 288.62 ms, 0.00% errors** and **`Locust`: 883 requests, 44.15 RPS, p95 150.00 ms, 0.00% errors**.

## 1. What This Repository Is For (Plain English)

An AI service that works for one user on a laptop can still collapse when 50 concurrent users hit it at once. This toolkit gives engineering teams two practical building blocks:
1. **Ready-to-Run Load Generators**: Real `k6` JavaScript and `Locust` Python load-test scripts that ramp concurrent traffic against any configured `TARGET_URL`.
2. **Automated Error-Budget Release Gate**: A zero-dependency Python analyzer that calculates exact Requests Per Second (RPS), p50 / p95 / p99 latency, and error-budget burn ratio—exiting `0` (`PASS`) or `1` (`FAIL`) inside Continuous Integration (CI) before a slow or flaky build reaches production.

## 2. Animated Workflow Process

<p align="center">
  <img src="assets/workflow-process.gif" alt="Production AI Load Benchmarking and Error-Budget CI Gate Workflow" width="900">
</p>

**Plain-English Explanation:** Virtual users from `k6` or `Locust` send staged concurrent traffic to the live **Lodeeka Railway AI Services** (**AI Gateway** and **Wayline AI**). Response timings and HTTP status codes flow into `BenchmarkAnalyzer`, which calculates exact latency percentiles and error-budget burn ratio against the team's Service Level Objective (SLO) policy and emits an automated `PASS`, `WARN`, or `FAIL` release decision.

## 3. Animated Architecture & Data Flow

<p align="center">
  <img src="assets/architecture-data-flow.gif" alt="Production Railway Load Telemetry Data Flow" width="900">
</p>

**Plain-English Explanation:** Load scripts under `scripts/` target configurable Railway production endpoints (`/health` and `/api/cache/stats`), producing latency telemetry that feeds the `benchmark-kit` Command-Line Interface (CLI) and JSON release-audit report—bridging live infrastructure load testing with automated pull-request quality gates.

## 4. Quickstart & Command-Line Interface (CLI)

```bash
pip install -e ".[dev]"
pytest -v

# Evaluate the verified production k6 baseline against default SLO thresholds
benchmark-kit analyze --preset k6-baseline --json

# Run a CI release gate against custom request sample telemetry
benchmark-kit gate --input samples.json --max-p95-ms 250 --max-error-rate 0.01

# Run live k6 or Locust load scenarios against any target URL
TARGET_URL=https://jay-lois-ai-gateway-production.up.railway.app k6 run scripts/k6_load_test.js
TARGET_URL=https://jay-lois-ai-gateway-production.up.railway.app locust -f scripts/locustfile.py --headless -u 20 -r 5 -t 20s
```

<details>
<summary><strong>Click to expand sample JSON release-gate output</strong></summary>

```json
{
  "status": "PASS",
  "error_budget_burn_ratio": 0.0,
  "summary": {
    "source": "k6",
    "total_requests": 6964,
    "requests_per_second": 125.05,
    "error_rate": 0.0,
    "latency": {
      "p50_ms": 106.61,
      "p95_ms": 155.29,
      "p99_ms": 288.62
    }
  },
  "violations": [],
  "warnings": []
}
```

</details>

## 5. Design Decisions, Tradeoffs & Known Limitations

- **Dual Harness Coverage (`k6` + `Locust`)**: Including both a Go-backed `k6` JavaScript harness and a Python `Locust` suite matches both platform-engineering and Python-ML team stacks.
- **Linear-Interpolated Percentiles**: `compute_percentile` uses deterministic linear interpolation so small sample sets in unit tests remain stable and reproducible across Python versions.
- **CI Isolation**: Unit tests validate percentile math, error-budget exhaustion, and script structure offline without hammering live production URLs on every commit.

## 6. Logical Pull Request (PR) Breakdown

| PR | Branch | Scope | Link |
|---|---|---|---|
| **PR #1** | `feat/core-schemas` | Typed request samples, percentile contracts, and error-budget policies | [View PR #1](https://github.com/lois4801/ai-load-benchmark-kit/pull/1) |
| **PR #2** | `feat/core-engine` | Real `k6` and `Locust` harnesses, `BenchmarkAnalyzer`, and production baselines | [View PR #2](https://github.com/lois4801/ai-load-benchmark-kit/pull/2) |
| **PR #3** | `feat/cli-and-reporting` | `benchmark-kit` CLI, JSON gate reports, and CI exit-code integration tests | [View PR #3](https://github.com/lois4801/ai-load-benchmark-kit/pull/3) |
| **PR #4** | `docs/animated-readme-and-architecture` | Animated Dark/Light SVG hero banners, 2 studio-grade GIFs, and executive README | [View PR #4](https://github.com/lois4801/ai-load-benchmark-kit/pull/4) |

---
Part of Jay Lois's **[Technical Proof Dossier](https://github.com/lois4801/ai-engineering-proof-hub)** · Live Portfolio: **[engrjaylois.lodeeka.com](https://engrjaylois.lodeeka.com)**
