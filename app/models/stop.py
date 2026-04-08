"""Stop SQLAlchemy model with geographic coordinates."""

from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean

from app.models.bus import Base


class Stop(Base):
    """Represents a bus stop, metro station, or ferry jetty."""

    __tablename__ = "stops"

    id = Column(Integer, primary_key=True, autoincrement=True)
    stop_code = Column(String(20), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False, index=True)
    display_name = Column(String(200), nullable=True)
    stop_type = Column(String(50), nullable=False, default="bus_stop")
    district = Column(String(50), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    address = Column(String(500), nullable=True)
    facilities = Column(String(500), nullable=True)  # Comma-separated: shelter, toilet, canteen
    is_major = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Stop {self.stop_code}: {self.name} ({self.latitude}, {self.longitude})>"
