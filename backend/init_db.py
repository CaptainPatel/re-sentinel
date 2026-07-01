from sqlalchemy import Column, Integer, Float, DateTime, String, create_engine
from sqlalchemy.orm import declarative_base
from datetime import datetime
import os
import time

Base = declarative_base()

class MetricRecord(Base):
    __tablename__ = "metrics_history"

    id = Column(Integer, primary_key=True, index=True)
    cpu_percent = Column(Float)
    memory_percent = Column(Float)
    disk_percent = Column(Float)
    recorded_at = Column(DateTime, default=datetime.utcnow)


class AnomalyRecord(Base):
    __tablename__ = "anomalies"

    id = Column(Integer, primary_key=True, index=True)
    metric_name = Column(String)
    value = Column(Float)
    threshold = Column(Float)
    severity = Column(String)
    detected_at = Column(DateTime, default=datetime.utcnow)


def get_database_url():
    user = os.getenv("POSTGRES_USER", "resentinel")
    password = os.getenv("POSTGRES_PASSWORD", "resentinel_pass")
    host = os.getenv("POSTGRES_HOST", "postgres")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "resentinel_db")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"


def init_database():
    db_url = get_database_url()
    engine = create_engine(db_url)

    retries = 10
    while retries > 0:
        try:
            Base.metadata.create_all(bind=engine)
            print("Database tables created successfully.")
            return
        except Exception as e:
            print(f"Database not ready yet, retrying... ({e})")
            retries -= 1
            time.sleep(3)

    raise Exception("Could not connect to database after multiple retries.")


if __name__ == "__main__":
    init_database()
