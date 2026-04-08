"""Route SQLAlchemy model."""

from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.orm import relationship

from app.models.bus import Base


class Route(Base):
    """Represents a transport route between two locations."""

    __tablename__ = "routes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    route_id = Column(String(30), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    origin = Column(String(100), nullable=False, index=True)
    destination = Column(String(100), nullable=False, index=True)
    via = Column(Text, nullable=True)  # Comma-separated intermediate stops
    distance_km = Column(Float, nullable=False)
    estimated_duration_minutes = Column(Integer, nullable=True)
    route_type = Column(String(50), nullable=False, default="bus")  # bus, metro, ferry
    district_origin = Column(String(50), nullable=True)
    district_destination = Column(String(50), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    services = relationship("BusService", back_populates="route")
    schedules = relationship("Schedule", back_populates="route")

    def __repr__(self):
        return f"<Route {self.route_id}: {self.origin} -> {self.destination}>"


# Fix missing import
from sqlalchemy import Boolean  # noqa: E402
