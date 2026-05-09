"""
🚀 NEXUS GATEWAY - Multi-Agent Ecosystem Security Core
------------------------------------------------------
This service provides the 'Zero-Trust' security layer for the
REAPER-Pro AI ecosystem, managing hardware-locked identity
verification and AI-generated script telemetry.

Design Patterns:
- Asymmetric Cryptography (RSA-256/AES-GCM)
- Modular Service Injection
- Async I/O for High-Throughput Agent Validation

© 2026 REAPER-Pro AI Labs. All rights reserved.
"""

from fastapi import FastAPI, Depends, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
import logging
import time
from .api import auth, admin, update
from .db.session import init_db
from .core.config import ROOT_DIR

from contextlib import asynccontextmanager

# ===================== System Logging (Industrial Grade) =====================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s (%(process)d) — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("NexusGateway")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize high-performance database session
    logger.info("Initializing Nexus Security Database Engine...")
    init_db()
    logger.info("Database initialized. Ready for Agentic validation.")
    yield
    logger.info("Shutting down Nexus Gateway...")

app = FastAPI(
    title="Nexus Security Gateway",
    description="Identity & Telemetry hub for the REAPER-Pro AI Ecosystem",
    version="2.1.0-industrial",
    lifespan=lifespan,
    docs_url="/api/v2/docs",
    redoc_url="/api/v2/redoc"
)

# ===================== Middleware: Agent Telemetry & Audit =====================
@app.middleware("http")
async def audit_agent_activity(request: Request, call_next):
    """
    Middleware to monitor and audit AI Agent requests for security and
    token consumption analysis.
    """
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time

    # Log high-signal telemetry for AI auditing
    logger.info(
        f"Agent_Req: {request.method} {request.url.path} | "
        f"Status: {response.status_code} | Latency: {process_time:.4f}s"
    )
    return response

# ===================== System Routes & Health Check =====================
@app.get("/health", tags=["System"])
def health_check():
    return {
        "status": "active",
        "service": "Nexus Gateway",
        "uptime_node": os.uname().nodename if hasattr(os, 'uname') else "win-host",
        "version": "2.1.0"
    }

# Mount static assets for the Admin Dashboard
STATIC_DIR = os.path.join(ROOT_DIR, "static")
os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# ===================== Admin & UI Routes =====================
@app.get("/admin", include_in_schema=False)
def admin_page():
    return FileResponse(os.path.join(ROOT_DIR, "admin.html"),
                        headers={"Cache-Control": "no-cache, no-store, must-revalidate"})

@app.get("/favicon.ico", include_in_schema=False)
def favicon():
    fav = os.path.join(ROOT_DIR, "static", "favicon.ico")
    return FileResponse(fav) if os.path.exists(fav) else None

# ===================== API Route Integration =====================
# Integrated with a modular approach to support horizontal scaling
app.include_router(auth.router, prefix="/api/v2/auth", tags=["Identity"])
app.include_router(admin.router, prefix="/api/v2/admin", tags=["Governance"])
app.include_router(update.router, prefix="/api/v2/update", tags=["Asset Delivery"])

logger.info("Nexus Gateway Engine initialized successfully.")
