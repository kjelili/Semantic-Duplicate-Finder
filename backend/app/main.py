"""
FastAPI main application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import health, connectors, scans, clusters

app = FastAPI(
    title="Semantic Duplicate Finder",
    description="Vector database cleaning tool that detects semantic duplicates",
    version="0.1.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(connectors.router, prefix="/api/connectors", tags=["connectors"])
app.include_router(scans.router, prefix="/api/scans", tags=["scans"])
app.include_router(clusters.router, prefix="/api/clusters", tags=["clusters"])


@app.get("/")
async def root():
    return {
        "name": "Semantic Duplicate Finder",
        "version": "0.1.0",
        "status": "running"
    }
