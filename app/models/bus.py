"""Bus and BusService SQLAlchemy models."""

from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship, DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""
    pass


class Bus(Base):
    """Represents a physical bus vehicle."""

    __tablename__ = "buses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    registration_number = Column(String(20), unique=True, nullable=False, index=True)
    bus_type = Column(String(50), nullable=False)  # ordinary, fast, superfast, ac, volvo
    operator = Column(String(100), nullable=False, default="KSRTC")
    depot_code = Column(String(10), nullable=True)
    capacity = Column(Integer, nullable=False, default=50)
    is_ac = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    last_location_update = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    services = relationship("BusService", back_populates="bus")

    def __repr__(self):
        return f"<Bus {self.registration_number} ({self.bus_type})>"


class BusService(Base):
    """Represents a bus service running on a specific route."""

    __tablename__ = "bus_services"

    id = Column(Integer, primary_key=True, autoincrement=True)
    service_number = Column(String(20), unique=True, nullable=False, index=True)
    bus_id = Column(Integer, ForeignKey("buses.id"), nullable=True)
    route_id = Column(Integer, ForeignKey("routes.id"), nullable=False)
    service_type = Column(String(50), nullable=False)  # superfast, fast, ordinary
    operator = Column(String(100), nullable=False, default="KSRTC")
    departure_time = Column(String(5), nullable=False)  # HH:MM format
    arrival_time = Column(String(5), nullable=False)
    frequency = Column(String(50), nullable=True)  # daily, weekdays, weekends
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    bus = relationship("Bus", back_populates="services")
    route = relationship("Route", back_populates="services")

    def __repr__(self):
        return f"<BusService {self.service_number} ({self.service_type})>"
