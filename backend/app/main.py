"""FastAPI application entry point.

This module creates and configures the FastAPI application instance.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import routes

app = FastAPI(
    title="Forest IoT Simulation API",
    description="Backend API for Forest IoT Ecological Monitoring Simulation System",
    version="0.1.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vue dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(routes.router, prefix="/api", tags=["simulation"])


@app.get("/")
async def root():
    """Root endpoint.

    Returns:
        Welcome message
    """
    return {
        "message": "Forest IoT Simulation API",
        "version": "0.1.0",
        "docs": "/docs",
    }
