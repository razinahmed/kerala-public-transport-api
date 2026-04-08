"""Tests for KSRTC and Metro scrapers."""

import pytest

from app.scrapers.ksrtc_scraper import KSRTCScraper
from app.scrapers.metro_scraper import MetroScraper


class TestKSRTCScraper:
    """Test KSRTC scraper functionality."""

    def test_scraper_initialization(self):
        """Test that scraper initializes with default settings."""
        scraper = KSRTCScraper()
        assert scraper.rate_limit == 2.0
        assert scraper._client is None

    def test_custom_rate_limit(self):
        """Test scraper with custom rate limit."""
        scraper = KSRTCScraper(rate_limit_seconds=5.0)
        assert scraper.rate_limit == 5.0

    def test_parse_empty_html(self):
        """Test parsing empty HTML returns empty list."""
        scraper = KSRTCScraper()
        result = scraper._parse_schedule_html("<html><body></body></html>")
        assert result == []

    def test_parse_html_with_table(self):
        """Test parsing HTML with a schedule table."""
        html = """
        <html><body>
        <table class="schedule-table">
            <tr><th>Service</th><th>Dep</th><th>Arr</th><th>Type</th><th>Fare</th></tr>
            <tr>
                <td>SF-101</td>
                <td>06:00</td>
                <td>10:30</td>
                <td>SuperFast</td>
                <td>210</td>
            </tr>
        </table>
        </body></html>
        """
        scraper = KSRTCScraper()
        result = scraper._parse_schedule_html(html)
        assert len(result) == 1
        assert result[0]["service_number"] == "SF-101"
        assert result[0]["departure"] == "06:00"
        assert result[0]["bus_type"] == "SuperFast"


class TestMetroScraper:
    """Test Metro scraper functionality."""

    def test_scraper_initialization(self):
        """Test that metro scraper initializes correctly."""
        scraper = MetroScraper()
        assert scraper.rate_limit == 2.0
        assert scraper._client is None

    def test_parse_empty_timetable(self):
        """Test parsing empty HTML returns empty list."""
        scraper = MetroScraper()
        result = scraper._parse_timetable_html("<html><body></body></html>")
        assert result == []

    def test_parse_timetable_with_data(self):
        """Test parsing HTML with timetable data."""
        html = """
        <html><body>
        <table class="timetable">
            <tr><th>Train</th><th>Aluva</th><th>Edapally</th><th>MG Road</th></tr>
            <tr>
                <td>T-01</td>
                <td>06:00</td>
                <td>06:18</td>
                <td>06:30</td>
            </tr>
            <tr>
                <td>T-02</td>
                <td>06:05</td>
                <td>06:23</td>
                <td>06:35</td>
            </tr>
        </table>
        </body></html>
        """
        scraper = MetroScraper()
        result = scraper._parse_timetable_html(html)
        assert len(result) == 2
        assert result[0]["Train"] == "T-01"
        assert result[0]["Aluva"] == "06:00"
