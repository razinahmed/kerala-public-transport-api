<p align="center">
  <img src="https://placehold.co/800x450/1a1a2e/ff4500?text=Kerala+Public+Transport+API" alt="Kerala Public Transport API Banner" width="800" />
</p>

<h1 align="center">Kerala Public Transport API</h1>

<p align="center">
  <strong>A comprehensive REST API for Kerala's public transport system — real-time bus schedules, route planning, fare calculation, and live tracking for KSRTC, private buses, metro, and water transport across all 14 districts.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-0.110+-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Redis-7-DC382D?style=for-the-badge&logo=redis&logoColor=white" alt="Redis" />
  <img src="https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker" />
  <img src="https://img.shields.io/badge/License-Proprietary-red?style=for-the-badge" alt="MIT License" />
</p>

---

## Overview

The **Kerala Public Transport API** provides a unified interface to access real-time and scheduled transport data for the entire state of Kerala. It covers **KSRTC (Kerala State Road Transport Corporation)**, private bus operators, **Kochi Metro**, and **water transport (ferries)** across all 14 districts — from Thiruvananthapuram to Kasaragod.

Whether you are building a travel app, a route planner, or a research tool, this API gives you everything you need to work with Kerala's public transport ecosystem.

---

## Features

| Feature | Description |
|---|---|
| **Bus Schedules** | Access KSRTC and private bus schedules for 200+ routes across Kerala |
| **Route Planning** | Dijkstra-based shortest path algorithm for optimal route suggestions |
| **Fare Calculation** | Accurate fare estimates based on distance, bus type, and concessions |
| **Live Tracking** | Real-time GPS-based bus location tracking via WebSocket |
| **Kochi Metro** | Full station data, timetables, and fare matrix for all 24 metro stations |
| **Water Transport** | Ferry schedules for Alappuzha, Ernakulam, and Kollam backwater routes |
| **Multi-District** | Coverage across all 14 Kerala districts with 50+ major bus stops |
| **KSRTC Depots** | Data from 19+ KSRTC depots including Thiruvananthapuram Central, Ernakulam, Kozhikode |
| **Caching** | Redis-powered caching for high-performance responses |
| **Data Scraping** | Automated scrapers for KSRTC and Kochi Metro schedule updates |

---

## Tech Stack

- **Framework**: FastAPI with async support
- **Database**: PostgreSQL with SQLAlchemy ORM and Alembic migrations
- **Cache**: Redis for response caching and rate limiting
- **Task Queue**: Celery for background scraping jobs
- **Scraping**: BeautifulSoup4 + httpx for KSRTC and Metro data
- **Containerization**: Docker and Docker Compose

---

## Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL 16+
- Redis 7+
- Docker (optional)

### Using Docker

```bash
git clone https://github.com/razinahmed/kerala-public-transport-api.git
cd kerala-public-transport-api
cp .env.example .env
docker compose up -d
```

The API will be available at `http://localhost:8000`.

### Manual Setup

```bash
git clone https://github.com/razinahmed/kerala-public-transport-api.git
cd kerala-public-transport-api
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your database and Redis credentials
alembic upgrade head
uvicorn app.main:app --reload
```

---

## API Documentation

Interactive docs are available at:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Endpoints

#### Buses

```bash
# List all bus services
curl http://localhost:8000/api/v1/buses

# Get a specific route
curl http://localhost:8000/api/v1/buses/TVM-EKM-SF01

# Search buses by origin and destination
curl "http://localhost:8000/api/v1/buses/search?origin=Thiruvananthapuram&destination=Kochi&date=2026-04-10"
```

#### Kochi Metro

```bash
# List all metro stations
curl http://localhost:8000/api/v1/metro/stations

# Get route between two stations
curl "http://localhost:8000/api/v1/metro/route?from=Aluva&to=Tripunithura"
```

#### Ferries

```bash
# List all ferry services
curl http://localhost:8000/api/v1/ferries

# Get ferry schedule
curl "http://localhost:8000/api/v1/ferries/schedule?route=Ernakulam-Vypin"
```

#### Fare Calculation

```bash
# Calculate fare between two stops
curl "http://localhost:8000/api/v1/fare/calculate?from=Thampanoor&to=Ernakulam+South&type=superfast"
```

---

## Architecture

```
kerala-public-transport-api/
├── app/
│   ├── main.py              # FastAPI application entry point
│   ├── routes/              # API route handlers
│   │   ├── bus_routes.py    # Bus schedule and search endpoints
│   │   ├── metro_routes.py  # Kochi Metro endpoints
│   │   ├── ferry_routes.py  # Water transport endpoints
│   │   └── fare_routes.py   # Fare calculation endpoints
│   ├── models/              # SQLAlchemy ORM models
│   │   ├── bus.py           # Bus and BusService models
│   │   ├── route.py         # Route model
│   │   ├── stop.py          # Stop model with coordinates
│   │   ├── schedule.py      # Schedule model
│   │   └── fare.py          # Fare model with per-km rates
│   ├── services/            # Business logic layer
│   │   ├── route_service.py       # Dijkstra route planning
│   │   ├── fare_service.py        # Fare calculation engine
│   │   ├── tracking_service.py    # Live GPS tracking
│   │   └── notification_service.py # Schedule alerts
│   ├── scrapers/            # Data collection
│   │   ├── ksrtc_scraper.py # KSRTC schedule scraper
│   │   └── metro_scraper.py # Kochi Metro data scraper
│   ├── utils/               # Shared utilities
│   │   ├── geo.py           # Haversine distance calculations
│   │   └── cache.py         # Redis cache wrapper
│   └── data/                # Static reference data
│       ├── districts.json   # All 14 Kerala districts
│       ├── major_stops.json # 50+ real bus stops
│       ├── sample_routes.json # 20+ real routes
│       └── ksrtc_depots.json  # 19+ KSRTC depot data
├── tests/                   # Test suite
├── alembic/                 # Database migrations
├── docker-compose.yml       # Multi-service orchestration
├── Dockerfile               # Container build
└── pyproject.toml           # Project metadata
```

---

## Data Sources

- **KSRTC Official Website**: Bus schedules, depot information, fare charts
- **Kochi Metro Rail Ltd (KMRL)**: Station data, metro timetables
- **Kerala State Water Transport Department (KSWTD)**: Ferry schedules
- **OpenStreetMap**: Geographic coordinates for stops and stations

---

## Development

```bash
# Run tests
make test

# Run linter
make lint

# Format code
make format

# Start development server
make dev
```

---

## Contributing

Contributions are welcome. Please open an issue first to discuss what you would like to change.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/add-autorickshaw-api`)
3. Commit your changes (`git commit -m 'Add autorickshaw fare API'`)
4. Push to the branch (`git push origin feature/add-autorickshaw-api`)
5. Open a Pull Request

---

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

## Keywords

Kerala Bus, KSRTC, Kerala Transport, Kochi Metro, Bus Routes Kerala, Kerala Public Transport, KSRTC Bus Schedule, Kerala Ferry, Alappuzha Boat, Thiruvananthapuram Bus, Ernakulam Transport, Kozhikode Bus Stand, Kerala Travel API, India Transport API

---

<p align="center">
  Made with dedication for the people of Kerala
</p>
