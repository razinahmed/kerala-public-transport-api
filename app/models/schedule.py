"""Schedule SQLAlchemy model."""

from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship

from app.models.bus import Base


class Schedule(Base):
    """Represents a scheduled departure for a route."""

    __tablename__ = "schedules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    route_id = Column(Integer, ForeignKey("routes.id"), nullable=False)
    service_number = Column(String(20), nullable=False)
    departure_time = Column(String(5), nullable=False)  # HH:MM
    arrival_time = Column(String(5), nullable=False)
    days_of_week = Column(String(50), nullable=False, default="daily")
    platform_number = Column(String(10), nullable=True)
    is_holiday_service = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    effective_from = Column(DateTime, nullable=True)
    effective_until = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    route = relationship("Route", back_populates="schedules")

    def __repr__(self):
        return f"<Schedule {self.service_number} dep:{self.departure_time}>"
