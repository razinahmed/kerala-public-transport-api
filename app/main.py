"""FastAPI application entry point for Kerala Public Transport API."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import bus_routes, metro_routes, ferry_routes, fare_routes


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup and shutdown events."""
    # Startup
    print("Starting Kerala Public Transport API...")
    yield
    # Shutdown
    print("Shutting down Kerala Public Transport API...")


app = FastAPI(
    title="Kerala Public Transport API",
    description=(
        "A comprehensive REST API for Kerala's public transport system — "
        "real-time bus schedules, route planning, fare calculation, and live "
        "tracking for KSRTC, private buses, metro, and water transport across "
        "all 14 districts."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(bus_routes.router, prefix="/api/v1", tags=["Buses"])
app.include_router(metro_routes.router, prefix="/api/v1", tags=["Kochi Metro"])
app.include_router(ferry_routes.router, prefix="/api/v1", tags=["Ferries"])
app.include_router(fare_routes.router, prefix="/api/v1", tags=["Fare"])


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint returning API status."""
    return {
        "name": "Kerala Public Transport API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "buses": "/api/v1/buses",
            "metro": "/api/v1/metro/stations",
            "ferries": "/api/v1/ferries",
            "fare": "/api/v1/fare/calculate",
        },
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
