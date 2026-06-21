import logging
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError

from app.config import get_settings
from app.data.repository import get_repository
from app.api.routes import router as api_router

load_dotenv()
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load dataset on startup (will pull from cache if exists, otherwise download/preprocess)
    get_repository().load_data()
    yield

app = FastAPI(
    title="Restaurant Recommender API",
    description="AI-powered restaurant recommendation service",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    error_msgs = []
    for error in errors:
        loc = ".".join([str(l) for l in error.get("loc", [])])
        msg = error.get("msg", "")
        error_msgs.append(f"{loc}: {msg}")
    
    return JSONResponse(
        status_code=400,
        content={"detail": "Validation error", "errors": error_msgs},
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )

app.include_router(api_router, prefix="/api/v1")

@app.get("/health")
def health_check() -> dict[str, str]:
    get_settings()
    repo = get_repository()
    return {
        "status": "ok",
        "dataset_loaded": str(repo.is_loaded),
        "total_records": str(len(repo.get_all())) if repo.is_loaded else "0"
    }
