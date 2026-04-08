"""Tests for bus route and metro endpoints."""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


class TestBusRoutes:
    """Test bus route API endpoints."""

    def test_list_buses(self):
        """Test listing all bus services."""
        response = client.get("/api/v1/buses")
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "results" in data
        assert isinstance(data["results"], list)

    def test_list_buses_with_district_filter(self):
        """Test filtering buses by district."""
        response = client.get("/api/v1/buses?district=Thiruvananthapuram")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data["results"], list)

    def test_list_buses_with_type_filter(self):
        """Test filtering buses by type."""
        response = client.get("/api/v1/buses?bus_type=superfast")
        assert response.status_code == 200
        data = response.json()
        for route in data["results"]:
            assert route["type"].lower() == "superfast"

    def test_list_buses_pagination(self):
        """Test bus listing pagination."""
        response = client.get("/api/v1/buses?limit=5&offset=0")
        assert response.status_code == 200
        data = response.json()
        assert data["limit"] == 5
        assert data["offset"] == 0
        assert len(data["results"]) <= 5

    def test_get_bus_route_by_id(self):
        """Test getting a specific route by ID."""
        response = client.get("/api/v1/buses/TVM-EKM-SF01")
        assert response.status_code == 200
        data = response.json()
        assert data["route_id"] == "TVM-EKM-SF01"
        assert data["type"] == "superfast"

    def test_get_bus_route_not_found(self):
        """Test getting a non-existent route."""
        response = client.get("/api/v1/buses/NONEXISTENT")
        assert response.status_code == 404

    def test_search_buses(self):
        """Test searching buses by origin and destination."""
        response = client.get(
            "/api/v1/buses/search?origin=Thampanoor&destination=Ernakulam"
        )
        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert data["total"] >= 1


class TestMetroRoutes:
    """Test Kochi Metro API endpoints."""

    def test_list_metro_stations(self):
        """Test listing all metro stations."""
        response = client.get("/api/v1/metro/stations")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 24
        assert data["line"] == "Blue Line"
        assert len(data["stations"]) == 24

    def test_list_metro_stations_by_zone(self):
        """Test filtering metro stations by zone."""
        response = client.get("/api/v1/metro/stations?zone=1")
        assert response.status_code == 200
        data = response.json()
        for station in data["stations"]:
            assert station["zone"] == 1

    def test_metro_route_aluva_to_tripunithura(self):
        """Test metro route from Aluva to Tripunithura (full line)."""
        response = client.get("/api/v1/metro/route?from=Aluva&to=Tripunithura")
        assert response.status_code == 200
        data = response.json()
        assert data["from"] == "Aluva"
        assert data["to"] == "Tripunithura"
        assert data["num_stops"] == 23
        assert data["direction"] == "Tripunithura"

    def test_metro_route_reverse(self):
        """Test metro route in reverse direction."""
        response = client.get("/api/v1/metro/route?from=Tripunithura&to=Aluva")
        assert response.status_code == 200
        data = response.json()
        assert data["direction"] == "Aluva"

    def test_metro_route_invalid_station(self):
        """Test metro route with invalid station name."""
        response = client.get("/api/v1/metro/route?from=InvalidStation&to=Aluva")
        assert response.status_code == 200
        data = response.json()
        assert "error" in data


class TestFerryRoutes:
    """Test ferry API endpoints."""

    def test_list_ferries(self):
        """Test listing all ferry services."""
        response = client.get("/api/v1/ferries")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] > 0
        assert "results" in data

    def test_list_ferries_by_district(self):
        """Test filtering ferries by district."""
        response = client.get("/api/v1/ferries?district=Ernakulam")
        assert response.status_code == 200
        data = response.json()
        for ferry in data["results"]:
            assert ferry["district"] == "Ernakulam"

    def test_ferry_schedule(self):
        """Test getting ferry schedule for a route."""
        response = client.get("/api/v1/ferries/schedule?route=Ernakulam-Vypin")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1


class TestHealthEndpoints:
    """Test health and root endpoints."""

    def test_root(self):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Kerala Public Transport API"
        assert data["status"] == "running"

    def test_health(self):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
