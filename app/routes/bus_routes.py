"""Bus schedule and search API endpoints."""

import json
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException, Query

router = APIRouter()

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _load_routes() -> list[dict]:
    """Load sample routes from JSON data file."""
    routes_file = DATA_DIR / "sample_routes.json"
    if routes_file.exists():
        with open(routes_file, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def _load_stops() -> list[dict]:
    """Load major stops from JSON data file."""
    stops_file = DATA_DIR / "major_stops.json"
    if stops_file.exists():
        with open(stops_file, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


@router.get("/buses")
async def list_buses(
    district: Optional[str] = Query(None, description="Filter by district"),
    bus_type: Optional[str] = Query(None, description="Filter by type: superfast, fast, ordinary"),
    limit: int = Query(20, ge=1, le=100, description="Number of results"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
):
    """
    List all bus services across Kerala.

    Returns KSRTC and private bus services with route details, timings,
    and bus type information. Supports filtering by district and bus type.
    """
    routes = _load_routes()

    if district:
        routes = [
            r for r in routes
            if district.lower() in r.get("origin", "").lower()
            or district.lower() in r.get("destination", "").lower()
        ]

    if bus_type:
        routes = [r for r in routes if r.get("type", "").lower() == bus_type.lower()]

    total = len(routes)
    paginated = routes[offset : offset + limit]

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "results": paginated,
    }


@router.get("/buses/{route_id}")
async def get_bus_route(route_id: str):
    """
    Get details of a specific bus route by route ID.

    Returns full route information including stops, timings, fare, and
    bus type for the given route identifier.
    """
    routes = _load_routes()
    for route in routes:
        if route.get("route_id") == route_id:
            return route

    raise HTTPException(status_code=404, detail=f"Route '{route_id}' not found")


@router.get("/buses/search")
async def search_buses(
    origin: str = Query(..., description="Origin city or stop name"),
    destination: str = Query(..., description="Destination city or stop name"),
    date: Optional[str] = Query(None, description="Travel date (YYYY-MM-DD)"),
    bus_type: Optional[str] = Query(None, description="Bus type filter"),
):
    """
    Search for buses between two locations.

    Finds all available bus services from origin to destination, optionally
    filtered by date and bus type. Returns matching routes with schedule info.
    """
    routes = _load_routes()
    results = []

    for route in routes:
        origin_match = origin.lower() in route.get("origin", "").lower()
        dest_match = destination.lower() in route.get("destination", "").lower()
        if origin_match and dest_match:
            if bus_type and route.get("type", "").lower() != bus_type.lower():
                continue
            results.append(route)

    return {
        "origin": origin,
        "destination": destination,
        "date": date,
        "total": len(results),
        "results": results,
    }
