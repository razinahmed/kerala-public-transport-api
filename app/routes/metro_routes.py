"""Kochi Metro API endpoints."""

from typing import Optional

from fastapi import APIRouter, Query

router = APIRouter()

KOCHI_METRO_STATIONS = [
    {"id": 1, "name": "Aluva", "code": "ALV", "lat": 10.1099, "lng": 76.3495, "zone": 1},
    {"id": 2, "name": "Pulinchodu", "code": "PLC", "lat": 10.0973, "lng": 76.3468, "zone": 1},
    {"id": 3, "name": "Companypady", "code": "CMP", "lat": 10.0878, "lng": 76.3398, "zone": 1},
    {"id": 4, "name": "Ambattukavu", "code": "AMB", "lat": 10.0791, "lng": 76.3335, "zone": 1},
    {"id": 5, "name": "Muttom", "code": "MTM", "lat": 10.0700, "lng": 76.3280, "zone": 2},
    {"id": 6, "name": "Kalamassery", "code": "KLM", "lat": 10.0583, "lng": 76.3218, "zone": 2},
    {"id": 7, "name": "CUSAT", "code": "CUS", "lat": 10.0467, "lng": 76.3185, "zone": 2},
    {"id": 8, "name": "Pathadipalam", "code": "PTD", "lat": 10.0390, "lng": 76.3120, "zone": 2},
    {"id": 9, "name": "Edapally", "code": "EDP", "lat": 10.0256, "lng": 76.3083, "zone": 3},
    {"id": 10, "name": "Changampuzha Park", "code": "CGP", "lat": 10.0155, "lng": 76.3048, "zone": 3},
    {"id": 11, "name": "Palarivattom", "code": "PLR", "lat": 10.0065, "lng": 76.3048, "zone": 3},
    {"id": 12, "name": "JLN Stadium", "code": "JLN", "lat": 9.9988, "lng": 76.2998, "zone": 3},
    {"id": 13, "name": "Kaloor", "code": "KLR", "lat": 9.9944, "lng": 76.2913, "zone": 4},
    {"id": 14, "name": "Town Hall", "code": "TWH", "lat": 9.9912, "lng": 76.2882, "zone": 4},
    {"id": 15, "name": "MG Road", "code": "MGR", "lat": 9.9833, "lng": 76.2823, "zone": 4},
    {"id": 16, "name": "Maharaja's College", "code": "MHC", "lat": 9.9800, "lng": 76.2850, "zone": 4},
    {"id": 17, "name": "Ernakulam South", "code": "EKS", "lat": 9.9790, "lng": 76.2890, "zone": 5},
    {"id": 18, "name": "Kadavanthra", "code": "KDV", "lat": 9.9720, "lng": 76.2930, "zone": 5},
    {"id": 19, "name": "Elamkulam", "code": "ELK", "lat": 9.9680, "lng": 76.2990, "zone": 5},
    {"id": 20, "name": "Vyttila", "code": "VYT", "lat": 9.9674, "lng": 76.3204, "zone": 5},
    {"id": 21, "name": "Thaikoodam", "code": "TKD", "lat": 9.9600, "lng": 76.3150, "zone": 6},
    {"id": 22, "name": "Pettah", "code": "PTH", "lat": 9.9530, "lng": 76.3100, "zone": 6},
    {"id": 23, "name": "SN Junction", "code": "SNJ", "lat": 9.9480, "lng": 76.3320, "zone": 6},
    {"id": 24, "name": "Tripunithura", "code": "TRP", "lat": 9.9467, "lng": 76.3437, "zone": 6},
]

# Fare matrix: base fare + per-zone charge
METRO_BASE_FARE = 10
METRO_PER_ZONE_FARE = 10
METRO_FREQUENCY_MINUTES = 5
METRO_SPEED_KM_PER_MIN = 0.6


@router.get("/metro/stations")
async def list_metro_stations(
    zone: Optional[int] = Query(None, description="Filter by fare zone (1-6)"),
):
    """
    List all Kochi Metro stations.

    Returns the full list of 24 operational Kochi Metro stations from Aluva
    to Tripunithura, with coordinates and fare zone information.
    """
    stations = KOCHI_METRO_STATIONS
    if zone is not None:
        stations = [s for s in stations if s["zone"] == zone]

    return {
        "total": len(stations),
        "line": "Blue Line",
        "operator": "Kochi Metro Rail Ltd (KMRL)",
        "stations": stations,
    }


@router.get("/metro/route")
async def get_metro_route(
    from_station: str = Query(..., alias="from", description="Origin station name"),
    to_station: str = Query(..., alias="to", description="Destination station name"),
):
    """
    Get metro route between two stations.

    Calculates the route, number of stops, estimated travel time, and fare
    for a journey between any two Kochi Metro stations.
    """
    from_idx = None
    to_idx = None

    for i, station in enumerate(KOCHI_METRO_STATIONS):
        if station["name"].lower() == from_station.lower():
            from_idx = i
        if station["name"].lower() == to_station.lower():
            to_idx = i

    if from_idx is None:
        return {"error": f"Station '{from_station}' not found"}
    if to_idx is None:
        return {"error": f"Station '{to_station}' not found"}

    if from_idx <= to_idx:
        route_stations = KOCHI_METRO_STATIONS[from_idx : to_idx + 1]
    else:
        route_stations = list(reversed(KOCHI_METRO_STATIONS[to_idx : from_idx + 1]))

    num_stops = abs(to_idx - from_idx)
    zones_crossed = abs(
        KOCHI_METRO_STATIONS[to_idx]["zone"] - KOCHI_METRO_STATIONS[from_idx]["zone"]
    )
    fare = METRO_BASE_FARE + (zones_crossed * METRO_PER_ZONE_FARE)
    travel_time_minutes = round(num_stops * (METRO_FREQUENCY_MINUTES * 0.4), 1)

    return {
        "from": KOCHI_METRO_STATIONS[from_idx]["name"],
        "to": KOCHI_METRO_STATIONS[to_idx]["name"],
        "num_stops": num_stops,
        "zones_crossed": zones_crossed,
        "fare_inr": fare,
        "estimated_time_minutes": travel_time_minutes,
        "stations": [s["name"] for s in route_stations],
        "direction": "Tripunithura" if from_idx < to_idx else "Aluva",
    }
