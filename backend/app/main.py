from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from datetime import datetime
import random
import os

# Import models to register them with SQLAlchemy
from .models import Claim, Document
from .core.database import create_tables

# Import routers
from .api.documents import router as documents_router
from .api.analysis import router as analysis_router
from .api.claims import router as claims_router
from .api.vectors import router as vectors_router
from .api.chronology import router as chronology_router

app = FastAPI(
    title="Employment Tribunal AI API",
    description="AI-Powered Employment Law Claims for English Courts - Document Management System",
    version="1.0.0"
)

# Create database tables on startup
@app.on_event("startup")
async def startup_event():
    create_tables()

# Include routers
app.include_router(documents_router)
app.include_router(analysis_router)
app.include_router(claims_router)
app.include_router(vectors_router)
app.include_router(chronology_router)

# Mount static files for admin interface
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "message": "Welcome to Employment Tribunal AI API!",
        "status": "running",
        "mode": "employment_tribunal",
        "ai_systems": "active",
        "document_storage": "aws_s3",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/admin/chroma")
async def chroma_admin():
    """Serve the ChromaDB admin interface."""
    static_file = os.path.join(os.path.dirname(__file__), "static", "chroma_admin.html")
    if os.path.exists(static_file):
        return FileResponse(static_file)
    else:
        return {"error": "Admin interface not found"}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "uptime": "running",
        "database": "connected",
        "document_storage": "aws_s3_ready",
        "timestamp": datetime.now().isoformat()
    }