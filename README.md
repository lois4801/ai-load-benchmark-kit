<div align="center">

<img src="assets/hero-banner.svg" alt="ai-load-benchmark-kit — Carbon Graphite & Laser Lime" width="1000">

<br/>

[![CI](https://github.com/lois4801/ai-load-benchmark-kit/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/ai-load-benchmark-kit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-111315?style=flat-square&labelColor=A3E635)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-1E293B?style=flat-square)
![Tests](https://img.shields.io/badge/tests-22%20passing-10B981?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)

<p><strong>AI Load Benchmark & Error-Budget Kit</strong> — Deterministic p50/p95/p99 latency percentile analysis, per-endpoint breakdown, and automated CI error-budget release gates for k6 and Locust.</p>

</div>

---

## 1. Architecture & Workflow Visuals

### Visual 1: Architecture Data Flow

<div align="center">
  <img src="assets/architecture-data-flow.gif" alt="ai-load-benchmark-kit — Architecture Data Flow" width="940">
</div>

**What this visual shows and why it matters:** Shows load-test samples flowing from k6/Locust runners into the Percentile & Throughput Aggregator, evaluated against Error Budget Policies to emit automated PASS/WARN/FAIL release verdicts.

### Visual 2: Workflow Process

<div align="center">
  <img src="assets/workflow-process.gif" alt="ai-load-benchmark-kit — Workflow Process" width="940">
</div>

**What this visual shows and why it matters:** Walks through synthetic stress ingestion, tail-latency detection, burn-ratio computation, and CI gate enforcement.

---

## 2. Why This Matters

Latency regressions and tail-latency spikes quietly erode AI user experience long before an endpoint returns HTTP 500. This kit turns raw k6, Locust, or custom load samples into exact percentile summaries, per-route error rates, and strict pass/warn/fail CI release gates.

---

## 3. Module & Capability Matrix

| Module | Core Primitives | Guarantees & Failure Modes Handled |
| --- | --- | --- |
| `analyzer.py` | BenchmarkAnalyzer, compute_percentile | Exact interpolated percentile calculations, per-endpoint aggregation, and SLO gate evaluation |
| `schemas.py` | RequestSample, ErrorBudgetPolicy, GateDecision | Typed telemetry contracts and burn-ratio enforcement |
| `cli.py` | benchmark-kit CLI | Runs preset k6/Locust baseline analysis or custom JSON/CSV load gates |

---

## 4. Quickstart & Runnable Walkthrough

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
benchmark-kit analyze --preset k6-baseline --json
```

---

## Multi-Language Implementations (TypeScript, Go, Java, C, C# / .NET 8 & SQLite SQL)

Alongside the primary Python package in `src/`, this repository includes native, zero-dependency domain implementations of **AI Load Benchmark Percentile & SLO Compliance Analyzer** under `implementations/` so engineering teams can adopt or benchmark the same core logic across polyglot stacks:

| Language / Runtime | Directory | Run / Verification Command |
| :--- | :--- | :--- |
| **TypeScript (Node 24)** | `implementations/typescript/` | `node --test implementations/typescript/index.test.ts` |
| **Go (1.21+)** | `implementations/go/` | `cd implementations/go && go test -v ./...` |
| **Java (21 LTS)** | `implementations/java/` | `cd implementations/java && javac CoreEngine.java CoreEngineTest.java && java CoreEngineTest` |
| **C (C11 / GCC)** | `implementations/c/` | `gcc -std=c11 -Wall -Wextra -Werror implementations/c/core.c implementations/c/test_core.c -lm -o /tmp/test_core && /tmp/test_core` |
| **C# / .NET 8 (xUnit)** | `implementations/csharp/` | `dotnet test implementations/csharp/CoreEngine.csproj` |
| **SQLite SQL** | `implementations/sql/` | `python3 -c "import sqlite3; c=sqlite3.connect(':memory:'); c.executescript(open('implementations/sql/schema.sql').read()); print('SQLite schema & seed OK')"` |

---

## 5. Verification & Quality Summary

| Check | Status | Details |
| --- | --- | --- |
| Automated Test Suite | Passing (`22` tests) | Covers core paths, boundary conditions, failure/recovery, adversarial inputs, and CLI smoke tests |
| Visual Identity | Bespoke Luxury Theme | `Carbon Graphite & Laser Lime` animated SVG hero (`assets/hero-banner.svg`) + animated workflow visual(s) |
| Runtime Footprint | `0 runtime` | Deterministic, local-first execution with reproducible seeds |
| Security & IP Hygiene | Verified (`0` leaks) | Zero secrets, zero private URLs, zero external credentials — see [`SECURITY.md`](SECURITY.md) |

---

## 6. Security & Scope Boundary

This repository is strictly a **standalone, synthetic open-source reference kit** designed for reproducible engineering verification, architecture evaluation, and CI testing. It contains **no production credentials, no private endpoints, and no proprietary application internals**. See [`SECURITY.md`](SECURITY.md) for responsible disclosure guidelines and [`LICENSE`](LICENSE) for MIT licensing terms.
