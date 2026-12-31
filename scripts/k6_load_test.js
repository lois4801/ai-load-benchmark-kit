import http from "k6/http";
import { check, sleep } from "k6";
import { Rate, Trend } from "k6/metrics";

const endpointLatency = new Trend("ai_endpoint_latency_ms", true);
const errorRate = new Rate("ai_endpoint_error_rate");

export const options = {
  stages: [
    { duration: "15s", target: 25 },
    { duration: "30s", target: 50 },
    { duration: "15s", target: 0 },
  ],
  thresholds: {
    http_req_duration: ["p(95)<250", "p(99)<500"],
    http_req_failed: ["rate<0.01"],
    ai_endpoint_error_rate: ["rate<0.01"],
  },
};

const TARGET_URL = __ENV.TARGET_URL || "https://jay-lois-ai-gateway-production.up.railway.app";

export default function () {
  const res = http.get(`${TARGET_URL}/health`, {
    tags: { service: "ai-gateway", endpoint: "health" },
  });

  endpointLatency.add(res.timings.duration);
  const ok = check(res, {
    "status is 200": (r) => r.status === 200,
    "p95 budget single-request check (<250ms)": (r) => r.timings.duration < 250,
  });
  errorRate.add(!ok);
  sleep(0.1);
}
