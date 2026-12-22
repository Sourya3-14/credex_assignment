from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi.errors import RateLimitExceeded

from app.config import settings
from app.db import close_pool, init_pool
from app.limiter import limiter
from app.routes.report_routes import router as report_router
from app.routes.workload_routes import router as workload_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_pool()
    try:
        yield
    finally:
        await close_pool()


app = FastAPI(
    title="Meterline LLM Cost Optimizer API",
    version="0.1.0",
    description="Plain-English LLM workload intake and deterministic cost optimization engine.",
    lifespan=lifespan,
)
app.state.limiter = limiter


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request: Request, exc: RateLimitExceeded) -> JSONResponse:
    """Return graceful fallback response when per-IP rate limit is exceeded."""
    return JSONResponse(
        status_code=429,
        content={
            "status": "fallback",
            "lines": [],
            "message": "Hourly AI intake limit reached for your IP. Please use the manual form.",
            "model_used": None,
        },
    )

origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(workload_router)
app.include_router(report_router)


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Simple health probe."""
    return {"status": "ok"}
