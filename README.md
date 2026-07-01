# Re-Sentinel 🛡️

A complete enterprise monitoring and intelligence platform built from scratch.
Watches over infrastructure in real-time, detects anomalies, and provides
full observability through metrics, logs, and dashboards.

## Architecture
Backend (FastAPI) → Prometheus → Grafana
↘ PostgreSQL (history)
↘ Redis (cache)

## Services

| Service | Purpose | Port |
|---------|---------|------|
| FastAPI Backend | Metrics API + business logic | 8000 |
| PostgreSQL | Permanent metric history | 5432 |
| Redis | Cache layer (10s TTL) | 6379 |
| Prometheus | Metrics collection (15s scrape) | 9090 |
| Grafana | Live dashboards | 3000 |

## Quick Start

```bash
# Clone the repo
git clone https://github.com/CaptainPatel/re-sentinel.git
cd re-sentinel

# Copy environment variables
cp .env.example .env
# Edit .env with your values

# Start all services
docker compose up --build -d

# Verify everything is running
docker compose ps
```

## API Endpoints

| Endpoint | Description |
|----------|-------------|
| `GET /` | Service status |
| `GET /health` | Health check |
| `GET /api/metrics` | Current metrics (Redis cached, 10s TTL) |
| `GET /api/history` | Historical metrics from PostgreSQL |
| `GET /metrics` | Prometheus scrape endpoint |

## Dashboards

- **Grafana**: http://localhost:3000 (admin / check .env)
- **Prometheus**: http://localhost:9090

## Tech Stack

- **Backend**: Python, FastAPI, SQLAlchemy, psycopg2, Redis
- **Databases**: PostgreSQL 16, Redis 7
- **Monitoring**: Prometheus, Grafana
- **Infrastructure**: Docker, Docker Compose

## Project Status

- [x] Week 1: Backend + Prometheus + Grafana
- [x] Week 2: PostgreSQL + Redis caching
- [ ] Week 3: Elasticsearch + Kibana + ML anomaly detection
- [ ] Week 4: Frontend + Nginx + Jenkins CI/CD
- [ ] Week 5: Auto-remediation + advanced ML
