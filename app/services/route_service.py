"""Route planning service using Dijkstra's shortest path algorithm."""

import heapq
import json
from pathlib import Path
from typing import Optional

from app.utils.geo import haversine_distance

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _load_stops() -> dict:
    """Load stops indexed by name."""
    stops_file = DATA_DIR / "major_stops.json"
    if stops_file.exists():
        with open(stops_file, "r", encoding="utf-8") as f:
            stops = json.load(f)
        return {s["name"]: s for s in stops}
    return {}


def _load_routes() -> list[dict]:
    """Load all routes."""
    routes_file = DATA_DIR / "sample_routes.json"
    if routes_file.exists():
        with open(routes_file, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def _build_graph() -> dict:
    """
    Build an adjacency graph from routes data.

    Each node is a stop name, edges are weighted by distance in km.
    """
    routes = _load_routes()
    graph: dict[str, list[tuple[str, float, str]]] = {}

    for route in routes:
        origin = route["origin"]
        destination = route["destination"]
        distance = route.get("distance_km", 0)
        route_id = route.get("route_id", "")

        if origin not in graph:
            graph[origin] = []
        if destination not in graph:
            graph[destination] = []

        graph[origin].append((destination, distance, route_id))
        graph[destination].append((origin, distance, route_id))

        # Add intermediate stops if available
        via_stops = route.get("via", [])
        if via_stops and isinstance(via_stops, list):
            prev_stop = origin
            segment_distance = distance / (len(via_stops) + 1)
            for stop in via_stops:
                if stop not in graph:
                    graph[stop] = []
                graph[prev_stop].append((stop, segment_distance, route_id))
                graph[stop].append((prev_stop, segment_distance, route_id))
                prev_stop = stop
            graph[prev_stop].append((destination, segment_distance, route_id))
            graph[destination].append((prev_stop, segment_distance, route_id))

    return graph


def find_shortest_route(
    origin: str, destination: str
) -> Optional[dict]:
    """
    Find the shortest route between two stops using Dijkstra's algorithm.

    Args:
        origin: Name of the origin stop.
        destination: Name of the destination stop.

    Returns:
        Dictionary with path, distance, and route details, or None if no path found.
    """
    graph = _build_graph()

    if origin not in graph:
        return {"error": f"Origin '{origin}' not found in route network"}
    if destination not in graph:
        return {"error": f"Destination '{destination}' not found in route network"}

    # Dijkstra's algorithm
    distances: dict[str, float] = {node: float("inf") for node in graph}
    distances[origin] = 0
    previous: dict[str, Optional[str]] = {node: None for node in graph}
    route_used: dict[str, str] = {}
    priority_queue: list[tuple[float, str]] = [(0, origin)]
    visited: set[str] = set()

    while priority_queue:
        current_distance, current_node = heapq.heappop(priority_queue)

        if current_node in visited:
            continue
        visited.add(current_node)

        if current_node == destination:
            break

        for neighbor, weight, route_id in graph.get(current_node, []):
            if neighbor in visited:
                continue
            new_distance = current_distance + weight
            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                previous[neighbor] = current_node
                route_used[neighbor] = route_id
                heapq.heappush(priority_queue, (new_distance, neighbor))

    # Reconstruct path
    if distances[destination] == float("inf"):
        return {"error": f"No route found between '{origin}' and '{destination}'"}

    path = []
    current = destination
    while current is not None:
        path.append(current)
        current = previous[current]
    path.reverse()

    # Collect routes used
    routes_in_path = []
    for stop in path[1:]:
        if stop in route_used:
            rid = route_used[stop]
            if not routes_in_path or routes_in_path[-1] != rid:
                routes_in_path.append(rid)

    return {
        "origin": origin,
        "destination": destination,
        "total_distance_km": round(distances[destination], 2),
        "stops": path,
        "num_stops": len(path),
        "routes_used": routes_in_path,
        "transfers": max(0, len(routes_in_path) - 1),
    }


def find_routes_from_stop(stop_name: str) -> list[dict]:
    """Find all direct routes available from a given stop."""
    routes = _load_routes()
    results = []

    for route in routes:
        if stop_name.lower() in route.get("origin", "").lower():
            results.append(route)
        elif stop_name.lower() in route.get("destination", "").lower():
            results.append(route)
        elif any(
            stop_name.lower() in v.lower()
            for v in route.get("via", [])
            if isinstance(route.get("via"), list)
        ):
            results.append(route)

    return results
