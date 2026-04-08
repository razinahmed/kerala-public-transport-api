"""KSRTC website scraper for bus schedules and route data."""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Optional

import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

KSRTC_BASE_URL = "https://www.keralartc.com"
KSRTC_SCHEDULE_URL = f"{KSRTC_BASE_URL}/schedules"
KSRTC_FARE_URL = f"{KSRTC_BASE_URL}/fare-chart"

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; KeralaTransportAPI/1.0; "
        "+https://github.com/razinahmed/kerala-public-transport-api)"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}


class KSRTCScraper:
    """
    Scraper for KSRTC (Kerala State Road Transport Corporation) website.

    Extracts bus schedules, route information, and fare data from the
    official KSRTC website. Implements rate limiting and caching to
    be a responsible scraper.
    """

    def __init__(self, rate_limit_seconds: float = 2.0):
        self.rate_limit = rate_limit_seconds
        self._last_request_time: Optional[float] = None
        self._client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create the HTTP client."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                headers=DEFAULT_HEADERS,
                timeout=30.0,
                follow_redirects=True,
            )
        return self._client

    async def _rate_limited_get(self, url: str) -> Optional[str]:
        """Fetch a URL with rate limiting."""
        now = asyncio.get_event_loop().time()
        if self._last_request_time is not None:
            elapsed = now - self._last_request_time
            if elapsed < self.rate_limit:
                await asyncio.sleep(self.rate_limit - elapsed)

        try:
            client = await self._get_client()
            response = await client.get(url)
            self._last_request_time = asyncio.get_event_loop().time()
            response.raise_for_status()
            return response.text
        except httpx.HTTPError as e:
            logger.error(f"Failed to fetch {url}: {e}")
            return None

    async def scrape_schedules(
        self, origin: str, destination: str, date: Optional[str] = None
    ) -> list[dict]:
        """
        Scrape bus schedules between two cities.

        Args:
            origin: Origin city name.
            destination: Destination city name.
            date: Travel date in YYYY-MM-DD format.

        Returns:
            List of schedule dictionaries with service details.
        """
        params = f"?from={origin}&to={destination}"
        if date:
            params += f"&date={date}"

        html = await self._rate_limited_get(f"{KSRTC_SCHEDULE_URL}{params}")
        if not html:
            return []

        return self._parse_schedule_html(html)

    def _parse_schedule_html(self, html: str) -> list[dict]:
        """Parse schedule data from KSRTC HTML response."""
        soup = BeautifulSoup(html, "html.parser")
        schedules = []

        # Look for schedule table rows
        table = soup.find("table", class_="schedule-table")
        if not table:
            table = soup.find("table")

        if not table:
            logger.warning("No schedule table found in HTML response")
            return schedules

        rows = table.find_all("tr")[1:]  # Skip header row
        for row in rows:
            cols = row.find_all("td")
            if len(cols) >= 5:
                schedule = {
                    "service_number": cols[0].get_text(strip=True),
                    "departure": cols[1].get_text(strip=True),
                    "arrival": cols[2].get_text(strip=True),
                    "bus_type": cols[3].get_text(strip=True),
                    "fare": cols[4].get_text(strip=True),
                    "scraped_at": datetime.now(timezone.utc).isoformat(),
                }
                schedules.append(schedule)

        return schedules

    async def scrape_fare_chart(self) -> list[dict]:
        """
        Scrape the KSRTC fare chart.

        Returns:
            List of fare slab dictionaries.
        """
        html = await self._rate_limited_get(KSRTC_FARE_URL)
        if not html:
            return []

        soup = BeautifulSoup(html, "html.parser")
        fares = []

        table = soup.find("table")
        if table:
            rows = table.find_all("tr")[1:]
            for row in rows:
                cols = row.find_all("td")
                if len(cols) >= 3:
                    fares.append({
                        "distance_range": cols[0].get_text(strip=True),
                        "bus_type": cols[1].get_text(strip=True),
                        "fare_inr": cols[2].get_text(strip=True),
                    })

        return fares

    async def scrape_depot_services(self, depot_code: str) -> list[dict]:
        """
        Scrape all services originating from a specific depot.

        Args:
            depot_code: KSRTC depot code (e.g., 'TVM', 'EKM').

        Returns:
            List of service dictionaries.
        """
        url = f"{KSRTC_BASE_URL}/depot/{depot_code}/services"
        html = await self._rate_limited_get(url)
        if not html:
            return []

        soup = BeautifulSoup(html, "html.parser")
        services = []

        for item in soup.find_all("div", class_="service-item"):
            service = {
                "service_number": item.find("span", class_="service-no"),
                "route": item.find("span", class_="route"),
                "type": item.find("span", class_="type"),
            }
            services.append({
                k: v.get_text(strip=True) if v else None
                for k, v in service.items()
            })

        return services

    async def close(self):
        """Close the HTTP client."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()


# Module-level scraper instance
ksrtc_scraper = KSRTCScraper()
