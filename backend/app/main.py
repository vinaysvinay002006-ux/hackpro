"""ATHLETIX FastAPI application entrypoint."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.routers import (
    athletes,
    auth,
    coaches_academies,
    extras,
    government,
    opportunities_sponsors,
    parents,
    safety,
    verifications_ai,
)

settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="National Athlete Opportunity, Intelligence & Development Network API",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

prefix = settings.API_V1_PREFIX
app.include_router(auth.router, prefix=prefix)
app.include_router(athletes.router, prefix=prefix)
app.include_router(coaches_academies.router, prefix=prefix)
app.include_router(parents.router, prefix=prefix)
app.include_router(opportunities_sponsors.router, prefix=prefix)
app.include_router(safety.router, prefix=prefix)
app.include_router(government.router, prefix=prefix)
app.include_router(verifications_ai.router, prefix=prefix)
app.include_router(extras.router, prefix=prefix)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": settings.APP_NAME, "version": settings.APP_VERSION}
