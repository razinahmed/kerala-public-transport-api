"""Ferry and water transport API endpoints."""

from typing import Optional

from fastapi import APIRouter, Query

router = APIRouter()

FERRY_SERVICES = [
    {
        "id": "FRY-EKM-VYP-01",
        "route": "Ernakulam-Vypin",
        "origin": "Ernakulam Boat Jetty",
        "destination": "Vypin",
        "operator": "KSWTD",
        "district": "Ernakulam",
        "frequency_minutes": 20,
        "first_service": "06:00",
        "last_service": "21:30",
        "fare_inr": 7,
        "duration_minutes": 15,
    },
    {
        "id": "FRY-EKM-FWB-01",
        "route": "Ernakulam-Fort Kochi",
        "origin": "Ernakulam Boat Jetty",
        "destination": "Fort Kochi",
        "operator": "KSWTD",
        "district": "Ernakulam",
        "frequency_minutes": 25,
        "first_service": "06:30",
        "last_service": "21:00",
        "fare_inr": 7,
        "duration_minutes": 20,
    },
    {
        "id": "FRY-EKM-MAT-01",
        "route": "Ernakulam-Mattancherry",
        "origin": "Ernakulam Boat Jetty",
        "destination": "Mattancherry",
        "operator": "KSWTD",
        "district": "Ernakulam",
        "frequency_minutes": 30,
        "first_service": "07:00",
        "last_service": "20:00",
        "fare_inr": 8,
        "duration_minutes": 25,
    },
    {
        "id": "FRY-ALP-KTN-01",
        "route": "Alappuzha-Kottayam",
        "origin": "Alappuzha Boat Jetty",
        "destination": "Kottayam",
        "operator": "KSWTD",
        "district": "Alappuzha",
        "frequency_minutes": 60,
        "first_service": "07:30",
        "last_service": "17:30",
        "fare_inr": 30,
        "duration_minutes": 150,
    },
    {
        "id": "FRY-ALP-CHG-01",
        "route": "Alappuzha-Changanassery",
        "origin": "Alappuzha Boat Jetty",
        "destination": "Changanassery",
        "operator": "KSWTD",
        "district": "Alappuzha",
        "frequency_minutes": 90,
        "first_service": "08:00",
        "last_service": "16:00",
        "fare_inr": 25,
        "duration_minutes": 120,
    },
    {
        "id": "FRY-KLM-GUR-01",
        "route": "Kollam-Guhanandapuram",
        "origin": "Kollam Boat Jetty",
        "destination": "Guhanandapuram",
        "operator": "KSWTD",
        "district": "Kollam",
        "frequency_minutes": 45,
        "first_service": "07:00",
        "last_service": "18:00",
        "fare_inr": 15,
        "duration_minutes": 40,
    },
    {
        "id": "FRY-ALP-KLM-01",
        "route": "Alappuzha-Kollam",
        "origin": "Alappuzha Boat Jetty",
        "destination": "Kollam Boat Jetty",
        "operator": "KSWTD",
        "district": "Alappuzha",
        "frequency_minutes": 0,
        "first_service": "10:30",
        "last_service": "10:30",
        "fare_inr": 400,
        "duration_minutes": 480,
        "note": "Daily tourist boat service through backwaters",
    },
]


@router.get("/ferries")
async def list_ferries(
    district: Optional[str] = Query(None, description="Filter by district"),
):
    """
    List all ferry and water transport services in Kerala.

    Returns ferry services operated by KSWTD (Kerala State Water Transport
    Department) across Ernakulam, Alappuzha, and Kollam backwater routes.
    """
    services = FERRY_SERVICES
    if district:
        services = [
            s for s in services if s["district"].lower() == district.lower()
        ]

    return {
        "total": len(services),
        "operator": "Kerala State Water Transport Department (KSWTD)",
        "results": services,
    }


@router.get("/ferries/schedule")
async def get_ferry_schedule(
    route: str = Query(..., description="Ferry route (e.g., Ernakulam-Vypin)"),
):
    """
    Get the schedule for a specific ferry route.

    Returns detailed timing and fare information for the specified ferry route.
    """
    matching = [
        s for s in FERRY_SERVICES
        if route.lower() in s["route"].lower()
    ]

    if not matching:
        return {"error": f"No ferry schedule found for route '{route}'", "results": []}

    return {
        "route": route,
        "total": len(matching),
        "results": matching,
    }
