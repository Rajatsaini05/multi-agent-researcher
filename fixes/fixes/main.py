from __future__ import annotations
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os


@asynccontextmanager
async def lifespan(app: FastAPI):
    from src.config import settings, logger
    from src.api.middleware import RequestLoggingMiddleware

    logger.info("Multi-Agent Researcher API starting up...")

    # Pre-load embedding model so first request is not slow
    from src.vectordb.embeddings import get_embedding_model
    get_embedding_model()
    logger.info("Embedding model pre-loaded (BERT all-MiniLM-L6-v2)")

    os.makedirs(settings.reports_dir, exist_ok=True)
    os.makedirs(settings.chroma_persist_dir, exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    logger.info(f"API ready at http://{settings.app_host}:{settings.app_port}")
    logger.info(f"Docs at http://{settings.app_host}:{settings.app_port}/docs")

    yield
    logger.info("API shutting down...")


def create_app() -> FastAPI:
    from src.config import settings, setup_logging
    setup_logging(debug=settings.app_debug)

    app = FastAPI(
        title="Multi-Agent Research Assistant",
        description="AI research assistant using MCP, LangGraph, RAG, and BERT.",
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    from src.api.middleware import RequestLoggingMiddleware
    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Import routes here — deferred so config loads first
    from src.api.routes.health import router as health_router
    from src.api.routes.research import router as research_router

    app.include_router(health_router)
    app.include_router(research_router)

    @app.get("/", tags=["Root"])
    async def root():
        return {
            "name": "Multi-Agent Research Assistant",
            "version": "1.0.0",
            "docs": "/docs",
            "health": "/health",
        }

    return app


app = create_app()
