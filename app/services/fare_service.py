"""Fare calculation service for Kerala public transport."""

import json
from pathlib import Path
from typing import Optional

from app.models.fare import FARE_RATES, CONCESSION_RATES
from app.utils.geo import haversine_distance

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _load_stops() -> dict:
    """Load stops indexed by name (case-insensitive)."""
    stops_file = DATA_DIR / "major_stops.json"
    if stops_file.exists():
        with open(stops_file, "r", encoding="utf-8") as f:
            stops = json.load(f)
        return {s["name"].lower(): s for s in stops}
    return {}


def _estimate_distance(from_stop: str, to_stop: str) -> Optional[float]:
    """Estimate distance between two stops using their coordinates."""
    stops = _load_stops()

    from_data = stops.get(from_stop.lower())
    to_data = stops.get(to_stop.lower())

    if not from_data or not to_data:
        # Try partial matching
        for name, data in stops.items():
            if from_stop.lower() in name:
                from_data = data
            if to_stop.lower() in name:
                to_data = data

    if from_data and to_data:
        return haversine_distance(
            from_data["lat"], from_data["lng"],
            to_data["lat"], to_data["lng"],
        )
    return None


def calculate_fare(
    from_stop: str,
    to_stop: str,
    bus_type: str = "ordinary",
    concession: Optional[str] = None,
) -> dict:
    """
    Calculate fare between two stops.

    Uses haversine distance between stop coordinates and applies the
    appropriate fare slab based on bus type. Road distance is estimated
    as 1.3x the straight-line distance to account for route deviations.

    Args:
        from_stop: Name of origin stop.
        to_stop: Name of destination stop.
        bus_type: Type of bus service.
        concession: Optional concession category.

    Returns:
        Dictionary with fare breakdown.
    """
    bus_type_lower = bus_type.lower()
    if bus_type_lower not in FARE_RATES:
        return {
            "error": f"Unknown bus type '{bus_type}'. Available: {', '.join(FARE_RATES.keys())}",
        }

    distance = _estimate_distance(from_stop, to_stop)
    if distance is None:
        return {
            "error": f"Could not find stops '{from_stop}' and/or '{to_stop}'",
            "hint": "Use exact stop names from /api/v1/buses endpoint",
        }

    # Apply road distance factor (straight line * 1.3 for road curves)
    road_distance = round(distance * 1.3, 2)

    rates = FARE_RATES[bus_type_lower]
    base_fare = rates["base"]
    per_km = rates["per_km"]
    minimum = rates["minimum"]

    calculated_fare = base_fare + (road_distance * per_km)
    fare = max(calculated_fare, minimum)
    fare = round(fare, 2)

    # Apply concession
    discount = 0.0
    concession_label = None
    if concession and concession.lower() in CONCESSION_RATES:
        concession_lower = concession.lower()
        discount_rate = CONCESSION_RATES[concession_lower]
        discount = round(fare * discount_rate, 2)
        concession_label = concession_lower
        fare = round(fare - discount, 2)

    return {
        "from": from_stop,
        "to": to_stop,
        "bus_type": bus_type_lower,
        "straight_line_distance_km": round(distance, 2),
        "estimated_road_distance_km": road_distance,
        "base_fare_inr": base_fare,
        "per_km_rate_inr": per_km,
        "fare_before_concession_inr": round(fare + discount, 2),
        "concession": concession_label,
        "discount_inr": discount,
        "total_fare_inr": fare,
        "currency": "INR",
    }
