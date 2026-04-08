"""Geographic utility functions including Haversine distance calculation."""

import math
from typing import Optional


# Earth's mean radius in kilometers
EARTH_RADIUS_KM = 6371.0


def haversine_distance(
    lat1: float, lng1: float, lat2: float, lng2: float
) -> float:
    """
    Calculate the great-circle distance between two points on Earth.

    Uses the Haversine formula to compute the shortest distance over
    the Earth's surface between two points specified by latitude and
    longitude in decimal degrees.

    Args:
        lat1: Latitude of point 1 in decimal degrees.
        lng1: Longitude of point 1 in decimal degrees.
        lat2: Latitude of point 2 in decimal degrees.
        lng2: Longitude of point 2 in decimal degrees.

    Returns:
        Distance in kilometers.
    """
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lng = math.radians(lng2 - lng1)

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lng / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return EARTH_RADIUS_KM * c


def bearing(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """
    Calculate the initial bearing from point 1 to point 2.

    Args:
        lat1: Latitude of point 1 in decimal degrees.
        lng1: Longitude of point 1 in decimal degrees.
        lat2: Latitude of point 2 in decimal degrees.
        lng2: Longitude of point 2 in decimal degrees.

    Returns:
        Bearing in degrees (0-360).
    """
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lng = math.radians(lng2 - lng1)

    x = math.sin(delta_lng) * math.cos(lat2_rad)
    y = (
        math.cos(lat1_rad) * math.sin(lat2_rad)
        - math.sin(lat1_rad) * math.cos(lat2_rad) * math.cos(delta_lng)
    )

    initial_bearing = math.atan2(x, y)
    compass_bearing = (math.degrees(initial_bearing) + 360) % 360

    return round(compass_bearing, 2)


def midpoint(lat1: float, lng1: float, lat2: float, lng2: float) -> tuple[float, float]:
    """
    Calculate the geographic midpoint between two coordinates.

    Returns:
        Tuple of (latitude, longitude) for the midpoint.
    """
    lat1_rad = math.radians(lat1)
    lng1_rad = math.radians(lng1)
    lat2_rad = math.radians(lat2)
    delta_lng = math.radians(lng2 - lng1)

    bx = math.cos(lat2_rad) * math.cos(delta_lng)
    by = math.cos(lat2_rad) * math.sin(delta_lng)

    mid_lat = math.atan2(
        math.sin(lat1_rad) + math.sin(lat2_rad),
        math.sqrt((math.cos(lat1_rad) + bx) ** 2 + by ** 2),
    )
    mid_lng = lng1_rad + math.atan2(by, math.cos(lat1_rad) + bx)

    return round(math.degrees(mid_lat), 6), round(math.degrees(mid_lng), 6)


def is_valid_coordinate(lat: float, lng: float) -> bool:
    """Check if coordinates are valid and within Kerala's approximate bounds."""
    return 8.0 <= lat <= 12.8 and 74.8 <= lng <= 77.5


def destination_point(
    lat: float, lng: float, bearing_deg: float, distance_km: float
) -> tuple[float, float]:
    """
    Calculate the destination point given a start point, bearing, and distance.

    Args:
        lat: Starting latitude in decimal degrees.
        lng: Starting longitude in decimal degrees.
        bearing_deg: Bearing in degrees.
        distance_km: Distance to travel in kilometers.

    Returns:
        Tuple of (latitude, longitude) for the destination.
    """
    lat_rad = math.radians(lat)
    lng_rad = math.radians(lng)
    bearing_rad = math.radians(bearing_deg)
    angular_distance = distance_km / EARTH_RADIUS_KM

    dest_lat = math.asin(
        math.sin(lat_rad) * math.cos(angular_distance)
        + math.cos(lat_rad) * math.sin(angular_distance) * math.cos(bearing_rad)
    )
    dest_lng = lng_rad + math.atan2(
        math.sin(bearing_rad) * math.sin(angular_distance) * math.cos(lat_rad),
        math.cos(angular_distance) - math.sin(lat_rad) * math.sin(dest_lat),
    )

    return round(math.degrees(dest_lat), 6), round(math.degrees(dest_lng), 6)
