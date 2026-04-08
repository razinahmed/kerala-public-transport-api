"""Fare SQLAlchemy model with per-km rate definitions."""

from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean

from app.models.bus import Base


class Fare(Base):
    """Represents fare rate configuration per bus type and distance slab."""

    __tablename__ = "fares"

    id = Column(Integer, primary_key=True, autoincrement=True)
    bus_type = Column(String(50), nullable=False, index=True)
    min_distance_km = Column(Float, nullable=False, default=0)
    max_distance_km = Column(Float, nullable=False, default=9999)
    base_fare_inr = Column(Float, nullable=False)
    per_km_rate_inr = Column(Float, nullable=False)
    minimum_fare_inr = Column(Float, nullable=False)
    concession_student_pct = Column(Float, default=50.0)
    concession_senior_pct = Column(Float, default=25.0)
    concession_disabled_pct = Column(Float, default=100.0)
    concession_freedom_fighter_pct = Column(Float, default=100.0)
    is_active = Column(Boolean, default=True)
    effective_from = Column(DateTime, nullable=True)
    effective_until = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Fare {self.bus_type}: {self.per_km_rate_inr}/km>"


# Default fare rates (per km in INR) used when database is unavailable
FARE_RATES = {
    "ordinary": {"base": 8, "per_km": 0.60, "minimum": 8},
    "fast": {"base": 10, "per_km": 0.75, "minimum": 10},
    "superfast": {"base": 12, "per_km": 0.90, "minimum": 12},
    "superdeluxe": {"base": 15, "per_km": 1.10, "minimum": 15},
    "ac": {"base": 25, "per_km": 1.80, "minimum": 25},
    "volvo": {"base": 35, "per_km": 2.50, "minimum": 35},
}

CONCESSION_RATES = {
    "student": 0.50,       # 50% discount
    "senior": 0.25,        # 25% discount
    "disabled": 1.00,      # 100% free
    "freedom_fighter": 1.00,  # 100% free
}
