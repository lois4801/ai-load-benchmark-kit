"""Reproducible Locust load-test scenario for production AI microservice endpoints."""

from __future__ import annotations

import os
from locust import HttpUser, between, task


class AIServiceLoadUser(HttpUser):
    """Simulates concurrent API clients exercising health and cache/telemetry endpoints."""

    wait_time = between(0.2, 0.8)
    host = os.getenv("TARGET_URL", "https://jay-lois-ai-gateway-production.up.railway.app")

    @task(3)
    def check_health(self) -> None:
        with self.client.get("/health", name="/health", catch_response=True) as resp:
            if resp.status_code != 200:
                resp.failure(f"Expected HTTP 200, got {resp.status_code}")

    @task(1)
    def check_cache_stats(self) -> None:
        with self.client.get("/api/cache/stats", name="/api/cache/stats", catch_response=True) as resp:
            if resp.status_code not in (200, 404):
                resp.failure(f"Unexpected status {resp.status_code}")
