"""Kochi Metro data scraper for schedule and fare information."""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Optional

import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

KMRL_BASE_URL = "https://kochimetro.org"
KMRL_TIMETABLE_URL = f"{KMRL_BASE_URL}/timetable"
KMRL_FARE_URL = f"{KMRL_BASE_URL}/fare"

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; KeralaTransportAPI/1.0; "
        "+https://github.com/razinahmed/kerala-public-transport-api)"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


class MetroScraper:
    """
    Scraper for Kochi Metro Rail Ltd (KMRL) website.

    Extracts timetable data, fare matrices, and service updates from
    the official Kochi Metro website.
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

    async def scrape_timetable(self, direction: str = "aluva_to_tripunithura") -> list[dict]:
        """
        Scrape Kochi Metro timetable.

        Args:
            direction: Train direction - 'aluva_to_tripunithura' or 'tripunithura_to_aluva'.

        Returns:
            List of timetable entries with departure times per station.
        """
        url = f"{KMRL_TIMETABLE_URL}?direction={direction}"
        html = await self._rate_limited_get(url)
        if not html:
            return []

        return self._parse_timetable_html(html)

    def _parse_timetable_html(self, html: str) -> list[dict]:
        """Parse timetable from KMRL HTML response."""
        soup = BeautifulSoup(html, "html.parser")
        timetable = []

        table = soup.find("table", class_="timetable")
        if not table:
            table = soup.find("table")

        if not table:
            logger.warning("No timetable table found in HTML response")
            return timetable

        headers = [th.get_text(strip=True) for th in table.find_all("th")]
        rows = table.find_all("tr")[1:]

        for row in rows:
            cols = row.find_all("td")
            if cols:
                entry = {}
                for i, col in enumerate(cols):
                    if i < len(headers):
                        entry[headers[i]] = col.get_text(strip=True)
                entry["scraped_at"] = datetime.now(timezone.utc).isoformat()
                timetable.append(entry)

        return timetable

    async def scrape_fare_matrix(self) -> list[dict]:
        """
        Scrape the metro fare matrix.

        Returns:
            List of fare entries with from/to station pairs and fares.
        """
        html = await self._rate_limited_get(KMRL_FARE_URL)
        if not html:
            return []

        soup = BeautifulSoup(html, "html.parser")
        fares = []

        table = soup.find("table", class_="fare-matrix")
        if table:
            headers = [th.get_text(strip=True) for th in table.find_all("th")]
            rows = table.find_all("tr")[1:]
            for row in rows:
                cols = row.find_all("td")
                if cols and len(cols) > 1:
                    station = cols[0].get_text(strip=True)
                    for i, col in enumerate(cols[1:], 1):
                        if i < len(headers):
                            fares.append({
                                "from": station,
                                "to": headers[i],
                                "fare_inr": col.get_text(strip=True),
                            })

        return fares

    async def scrape_service_updates(self) -> list[dict]:
        """Scrape latest service updates and announcements."""
        url = f"{KMRL_BASE_URL}/updates"
        html = await self._rate_limited_get(url)
        if not html:
            return []

        soup = BeautifulSoup(html, "html.parser")
        updates = []

        for article in soup.find_all("article"):
            title = article.find("h2") or article.find("h3")
            date = article.find("time") or article.find("span", class_="date")
            content = article.find("p")

            updates.append({
                "title": title.get_text(strip=True) if title else None,
                "date": date.get_text(strip=True) if date else None,
                "content": content.get_text(strip=True) if content else None,
                "scraped_at": datetime.now(timezone.utc).isoformat(),
            })

        return updates

    async def close(self):
        """Close the HTTP client."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()


# Module-level scraper instance
metro_scraper = MetroScraper()
