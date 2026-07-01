import psutil
import time
import json
import redis
from datetime import datetime
from fastapi import FastAPI
from fastapi.responses import Response
from prometheus_client import Gauge, Counter, generate_latest, CONTENT_TYPE_LATEST
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

from init_db import MetricRecord, get_database_url, init_database

app = FastAPI(title="Re-Sentinel Backend")

# --- Prometheus Metrics ---
CPU_USAGE = Gauge('cpu_usage_percent', 'Current CPU usage in percent')
MEMORY_USAGE = Gauge('memory_usage_percent', 'Current memory usage in percent')
DISK_USAGE = Gauge('disk_usage_percent', 'Current disk usage in percent')
REQUEST_COUNT = Counter('request_count_total', 'Total number of requests received')
CACHE_HITS = Counter('cache_hits_total', 'Total number of Redis cache hits')
CACHE_MISSES = Counter('cache_misses_total', 'Total number of Redis cache misses')

# --- Database Setup ---
engine = create_engine(get_database_url())
SessionLocal = sessionmaker(bind=engine)

# --- Redis Setup ---
redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True
)

CACHE_KEY = "metrics:current"
CACHE_TTL_SECONDS = 10


@app.on_event("startup")
def startup_event():
    init_database()
    print("Backend startup complete. Database ready.")


def read_system_metrics():
    cpu = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent
    return cpu, memory, disk


def save_to_database(cpu, memory, disk):
    session = SessionLocal()
    try:
        record = MetricRecord(
            cpu_percent=cpu,
            memory_percent=memory,
            disk_percent=disk,
            recorded_at=datetime.utcnow()
        )
        session.add(record)
        session.commit()
    finally:
        session.close()


@app.get("/")
def home():
    return {"service": "Re-Sentinel", "status": "online"}


@app.get("/health")
def health():
    return {"status": "healthy", "timestamp": time.time()}


@app.get("/api/metrics")
def get_metrics():
    REQUEST_COUNT.inc()

    cached = redis_client.get(CACHE_KEY)
    if cached:
        CACHE_HITS.inc()
        data = json.loads(cached)
        data["source"] = "cache"
        return data

    CACHE_MISSES.inc()
    cpu, memory, disk = read_system_metrics()

    CPU_USAGE.set(cpu)
    MEMORY_USAGE.set(memory)
    DISK_USAGE.set(disk)

    save_to_database(cpu, memory, disk)

    data = {
        "cpu_percent": cpu,
        "memory_percent": memory,
        "disk_percent": disk,
        "timestamp": time.time(),
        "source": "live"
    }

    redis_client.setex(CACHE_KEY, CACHE_TTL_SECONDS, json.dumps(data))

    return data


@app.get("/api/history")
def get_history(limit: int = 20):
    session = SessionLocal()
    try:
        records = (
            session.query(MetricRecord)
            .order_by(MetricRecord.id.desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "id": r.id,
                "cpu_percent": r.cpu_percent,
                "memory_percent": r.memory_percent,
                "disk_percent": r.disk_percent,
                "recorded_at": r.recorded_at.isoformat()
            }
            for r in records
        ]
    finally:
        session.close()


@app.get("/metrics")
def prometheus_metrics():
    REQUEST_COUNT.inc()
    cpu, memory, disk = read_system_metrics()

    CPU_USAGE.set(cpu)
    MEMORY_USAGE.set(memory)
    DISK_USAGE.set(disk)

    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
