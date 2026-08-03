from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config.settings import settings
from app.core.logging.logger import logger
from app.middleware.exception_middleware import ExceptionHandlingMiddleware
from app.api.v1.router import api_router

from app.middleware.observability import ObservabilityMiddleware

app = FastAPI(
    title="NeuCareFlow Backend",
    description="Explainable Healthcare Intelligence Platform for Continuous Readmission Prediction",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Observability and Exception handling middleware
app.add_middleware(ObservabilityMiddleware)
app.add_middleware(ExceptionHandlingMiddleware)

# Include API Router
app.include_router(api_router, prefix=settings.API_V1_PREFIX)

@app.on_event("startup")
async def startup_event():
    logger.info("Starting NeuCareFlow Backend Services...", env=settings.ENVIRONMENT)

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down NeuCareFlow Backend Services...")

@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "api_version": "1.0.0"
    }
