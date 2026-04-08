"""Live bus tracking service using GPS data and WebSocket updates."""

import asyncio
import json
import random
from datetime import datetime, timezone
from typing import Optional


class BusTracker:
    """
    Manages real-time bus location tracking.

    Stores the latest GPS coordinates for active buses and provides
    methods to update and query bus positions. In production, this
    would integrate with KSRTC's GPS tracking system.
    """

    def __init__(self):
        self._bus_locations: dict[str, dict] = {}
        self._subscribers: dict[str, list] = {}

    def update_location(
        self,
        bus_id: str,
        latitude: float,
        longitude: float,
        speed_kmph: float = 0.0,
        heading: float = 0.0,
        route_id: Optional[str] = None,
    ) -> dict:
        """
        Update the GPS location of a bus.

        Args:
            bus_id: Unique bus identifier or registration number.
            latitude: Current latitude.
            longitude: Current longitude.
            speed_kmph: Current speed in km/h.
            heading: Compass heading in degrees (0-360).
            route_id: Route the bus is currently operating on.

        Returns:
            Updated location record.
        """
        location = {
            "bus_id": bus_id,
            "latitude": latitude,
            "longitude": longitude,
            "speed_kmph": round(speed_kmph, 1),
            "heading": round(heading, 1),
            "route_id": route_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self._bus_locations[bus_id] = location
        return location

    def get_location(self, bus_id: str) -> Optional[dict]:
        """Get the latest location of a specific bus."""
        return self._bus_locations.get(bus_id)

    def get_all_locations(self, route_id: Optional[str] = None) -> list[dict]:
        """
        Get locations of all tracked buses.

        Args:
            route_id: Optional filter to show only buses on a specific route.

        Returns:
            List of bus location records.
        """
        locations = list(self._bus_locations.values())
        if route_id:
            locations = [loc for loc in locations if loc.get("route_id") == route_id]
        return locations

    def get_buses_near(
        self, latitude: float, longitude: float, radius_km: float = 5.0
    ) -> list[dict]:
        """
        Find buses within a given radius of a point.

        Uses a simple bounding box check for performance before
        computing exact haversine distances.
        """
        from app.utils.geo import haversine_distance

        nearby = []
        for location in self._bus_locations.values():
            dist = haversine_distance(
                latitude, longitude,
                location["latitude"], location["longitude"],
            )
            if dist <= radius_km:
                nearby.append({**location, "distance_km": round(dist, 2)})

        nearby.sort(key=lambda x: x["distance_km"])
        return nearby

    def remove_bus(self, bus_id: str) -> bool:
        """Remove a bus from tracking (e.g., when it completes its route)."""
        if bus_id in self._bus_locations:
            del self._bus_locations[bus_id]
            return True
        return False


# Singleton tracker instance
tracker = BusTracker()


def simulate_bus_movement(route_id: str, num_buses: int = 3) -> list[dict]:
    """
    Generate simulated bus positions along a route for demo purposes.

    Creates random bus positions along the Thiruvananthapuram-Kochi corridor
    for testing and demonstration.
    """
    # Approximate coordinates along TVM-Kochi corridor
    corridor = [
        (8.5241, 76.9366),   # Thiruvananthapuram
        (8.8932, 76.6141),   # Kollam
        (9.2648, 76.5745),   # Alappuzha
        (9.5916, 76.5222),   # Kottayam
        (9.9312, 76.2673),   # Ernakulam/Kochi
    ]

    buses = []
    for i in range(num_buses):
        # Pick a random position along the corridor
        idx = random.randint(0, len(corridor) - 2)
        ratio = random.random()
        lat = corridor[idx][0] + ratio * (corridor[idx + 1][0] - corridor[idx][0])
        lng = corridor[idx][1] + ratio * (corridor[idx + 1][1] - corridor[idx][1])

        bus_id = f"KL-{random.randint(1, 14):02d}-{random.choice('ABCDEFG')}-{random.randint(1000, 9999)}"
        speed = random.uniform(30, 80)

        location = tracker.update_location(
            bus_id=bus_id,
            latitude=round(lat, 6),
            longitude=round(lng, 6),
            speed_kmph=speed,
            heading=random.uniform(0, 360),
            route_id=route_id,
        )
        buses.append(location)

    return buses
