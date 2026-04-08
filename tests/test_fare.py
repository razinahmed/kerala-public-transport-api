"""Tests for fare calculation service."""

import pytest

from app.services.fare_service import calculate_fare
from app.utils.geo import haversine_distance


class TestFareCalculation:
    """Test fare calculation logic."""

    def test_calculate_ordinary_fare(self):
        """Test ordinary bus fare calculation."""
        result = calculate_fare(
            "Thampanoor Bus Station", "Kollam KSRTC", "ordinary"
        )
        assert "total_fare_inr" in result
        assert result["bus_type"] == "ordinary"
        assert result["total_fare_inr"] > 0

    def test_calculate_superfast_fare(self):
        """Test superfast bus fare calculation."""
        result = calculate_fare(
            "Thampanoor Bus Station", "Ernakulam KSRTC Bus Stand", "superfast"
        )
        assert result["bus_type"] == "superfast"
        assert result["total_fare_inr"] > 0

    def test_superfast_more_than_ordinary(self):
        """Test that superfast fare is higher than ordinary for same route."""
        ordinary = calculate_fare(
            "Thampanoor Bus Station", "Kollam KSRTC", "ordinary"
        )
        superfast = calculate_fare(
            "Thampanoor Bus Station", "Kollam KSRTC", "superfast"
        )
        assert superfast["total_fare_inr"] > ordinary["total_fare_inr"]

    def test_student_concession(self):
        """Test student concession discount."""
        full = calculate_fare(
            "Thampanoor Bus Station", "Kollam KSRTC", "ordinary"
        )
        student = calculate_fare(
            "Thampanoor Bus Station", "Kollam KSRTC", "ordinary", "student"
        )
        assert student["total_fare_inr"] < full["total_fare_inr"]
        assert student["concession"] == "student"
        assert student["discount_inr"] > 0

    def test_disabled_concession_free(self):
        """Test that disabled concession gives 100% discount."""
        result = calculate_fare(
            "Thampanoor Bus Station", "Kollam KSRTC", "ordinary", "disabled"
        )
        assert result["total_fare_inr"] == 0
        assert result["concession"] == "disabled"

    def test_invalid_bus_type(self):
        """Test error for invalid bus type."""
        result = calculate_fare(
            "Thampanoor Bus Station", "Kollam KSRTC", "helicopter"
        )
        assert "error" in result

    def test_invalid_stop(self):
        """Test error for non-existent stop."""
        result = calculate_fare(
            "Nonexistent Stop", "Another Fake Stop", "ordinary"
        )
        assert "error" in result

    def test_volvo_fare_highest(self):
        """Test that Volvo fare is the highest tier."""
        ordinary = calculate_fare(
            "Thampanoor Bus Station", "Ernakulam KSRTC Bus Stand", "ordinary"
        )
        volvo = calculate_fare(
            "Thampanoor Bus Station", "Ernakulam KSRTC Bus Stand", "volvo"
        )
        assert volvo["total_fare_inr"] > ordinary["total_fare_inr"]


class TestHaversineDistance:
    """Test geographic distance calculations."""

    def test_tvm_to_kochi(self):
        """Test distance from Thiruvananthapuram to Kochi."""
        dist = haversine_distance(8.5241, 76.9366, 9.9312, 76.2673)
        # Straight-line distance should be approximately 155-165 km
        assert 150 < dist < 170

    def test_zero_distance(self):
        """Test distance between same point is zero."""
        dist = haversine_distance(8.5241, 76.9366, 8.5241, 76.9366)
        assert dist == 0.0

    def test_symmetry(self):
        """Test that distance is symmetric."""
        d1 = haversine_distance(8.5241, 76.9366, 11.2588, 75.7804)
        d2 = haversine_distance(11.2588, 75.7804, 8.5241, 76.9366)
        assert abs(d1 - d2) < 0.001
