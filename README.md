# Pay-API Monitoring Stack — Week 9 Assignment

A complete observability stack: Prometheus for metrics, Loki for logs, Grafana for dashboards. All wrapped around a small Flask "pay-api" application that emits realistic metrics and logs.

**Author:** globalitunu
**Bootcamp:** She Codes Africa DevOps — Week 9

---

## What's in here

| Service | Image | Port | Purpose |
|---------|-------|------|---------|
| pay-api | (built locally) | 5000 | Flask app, instrumented with `prometheus_client` |
| traffic-generator | alpine/curl | — | Hits `/payment` continuously so dashboards have data |
| node-exporter | prom/node-exporter | 9100 | Host system metrics (CPU, memory, disk) |
| prometheus | prom/prometheus | 9090 | Scrapes targets every 15s, stores in TSDB |
| grafana | grafana/grafana | 3000 | Dashboards (login: admin/admin) |
| loki | grafana/loki | 3100 | Log aggregation |
| alloy | grafana/alloy | 12345 | Reads container logs, forwards to Loki |

---

## How it fits together

```
                ┌──────────────┐
                │   Browser    │
                └──────┬───────┘
                       │ port 3000
                       v
                ┌──────────────┐    queries
                │   Grafana    │──────────┐
                └──────────────┘          │
                                          v
                  ┌───────────────────────┴──────────────────┐
                  │                                          │
                  v                                          v
          ┌────────────┐                           ┌────────────┐
          │ Prometheus │ ◄── scrapes /metrics      │    Loki    │ ◄── push
          └─────┬──────┘                           └─────┬──────┘
                │                                        │
        ┌───────┴────────┐                               │
        v                v                               │
  ┌──────────┐  ┌────────────────┐                ┌─────────────┐
  │ pay-api  │  │ node-exporter  │                │   Alloy     │
  │ (5000)   │  │   (9100)       │                │ (reads      │
  └────┬─────┘  └────────────────┘                │  Docker     │
       ▲                                          │  logs)      │
       │ HTTP requests                            └──────┬──────┘
       │                                                 │
  ┌────┴──────────────┐                                  │
  │ traffic-generator │                  reads container logs from
  │ (curl loop)       │                  /var/run/docker.sock
  └───────────────────┘
```

---

## Run it

```bash
docker compose up -d --build
```

That's the whole thing. Wait ~30 seconds for everything to start, then:

- Pay-api welcome page: `http://localhost:5000`
- Pay-api metrics: `http://localhost:5000/metrics`
- Prometheus UI: `http://localhost:9090`
- Grafana: `http://localhost:3000` (admin/admin)

For full setup including the Grafana panels for the assignment, see `SUBMISSION-GUIDE.md`.

---

## File layout

```
monitoring-stack/
├── docker-compose.yml
├── README.md
├── SUBMISSION-GUIDE.md
├── .gitignore
├── config/
│   ├── prometheus.yml         ← 3 scrape jobs
│   ├── loki-config.yml        ← TSDB storage on filesystem
│   └── alloy-config.alloy     ← Docker → Loki pipeline
├── pay-api/
│   ├── app.py                 ← Flask app with Prometheus metrics
│   ├── requirements.txt       ← flask, prometheus_client, gunicorn
│   └── Dockerfile             ← Python 3.11 + gunicorn
└── traffic-generator/
    └── generate-traffic.sh    ← curl loop hitting /payment
```

---

## The Week 9 assignment

The bootcamp's Class 2 walks through building one panel showing CPU rate. The Week 9 assignment adds a second panel:

> **Memory usage panel:** PromQL query `(node_memory_MemTotal_bytes - node_memory_MemFree_bytes) / 1024 / 1024`, with the panel unit set to **Megabytes**.

The submission guide has the full click-by-click for both panels.
