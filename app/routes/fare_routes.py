"""Fare calculation API endpoints."""

from typing import Optional

from fastapi import APIRouter, Query

from app.services.fare_service import calculate_fare

router = APIRouter()


@router.get("/fare/calculate")
async def calculate_transport_fare(
    from_stop: str = Query(..., alias="from", description="Origin stop name"),
    to_stop: str = Query(..., alias="to", description="Destination stop name"),
    bus_type: str = Query(
        "ordinary",
        alias="type",
        description="Bus type: ordinary, fast, superfast, superdeluxe, ac, volvo",
    ),
    concession: Optional[str] = Query(
        None,
        description="Concession type: student, senior, disabled, freedom_fighter",
    ),
):
    """
    Calculate fare between two stops.

    Computes the fare based on distance between stops, bus type, and any
    applicable concession categories. Supports KSRTC fare slabs for
    ordinary, fast passenger, superfast, super deluxe, AC, and Volvo services.
    """
    result = calculate_fare(from_stop, to_stop, bus_type, concession)
    return result
