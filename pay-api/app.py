"""
pay-api — minimal Flask app instrumented with Prometheus metrics.

Endpoints:
  GET /          — welcome page
  GET /payment   — simulated payment with random latency and 5% failure rate
  GET /metrics   — Prometheus scrape endpoint

Metrics exposed:
  http_requests_total{method, endpoint, status}     — Counter
  http_request_duration_seconds{method, endpoint}   — Histogram
  payment_success_total                             — Counter
  payment_failure_total                             — Counter
  pay_api_up                                        — Gauge
"""

import random
import time

from flask import Flask, Response, jsonify
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    Counter,
    Gauge,
    Histogram,
    generate_latest,
)

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Metric definitions
# ---------------------------------------------------------------------------
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)

REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "endpoint"],
    buckets=[0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5],
)

PAYMENT_SUCCESS = Counter("payment_success_total", "Successful payments")
PAYMENT_FAILURE = Counter("payment_failure_total", "Failed payments")

APP_UP = Gauge("pay_api_up", "Whether pay-api is running")
APP_UP.set(1)


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    """Welcome page."""
    start = time.time()
    REQUEST_COUNT.labels(method="GET", endpoint="/", status="200").inc()
    REQUEST_LATENCY.labels(method="GET", endpoint="/").observe(time.time() - start)
    return "<h1>Welcome to Pay-API</h1><p>Try /payment or /metrics</p>"


@app.route("/payment")
def payment():
    """Simulated payment endpoint with random latency and 5% failure rate."""
    start = time.time()
    delay = random.uniform(0.05, 0.5)
    time.sleep(delay)

    if random.random() < 0.05:
        PAYMENT_FAILURE.inc()
        REQUEST_COUNT.labels(method="GET", endpoint="/payment", status="500").inc()
        REQUEST_LATENCY.labels(method="GET", endpoint="/payment").observe(time.time() - start)
        return jsonify({"status": "error", "reason": "simulated failure"}), 500

    PAYMENT_SUCCESS.inc()
    REQUEST_COUNT.labels(method="GET", endpoint="/payment", status="200").inc()
    REQUEST_LATENCY.labels(method="GET", endpoint="/payment").observe(time.time() - start)
    return jsonify({"status": "success", "amount": round(random.uniform(10, 500), 2)})


@app.route("/metrics")
def metrics():
    """Prometheus scrape endpoint."""
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    # Direct run (for local dev). In Docker, gunicorn is used instead.
    app.run(host="0.0.0.0", port=5000, debug=False)
