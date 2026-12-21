from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from langgraph.checkpoint.memory import InMemorySaver

from app.api.deps import RateLimiter
from app.api.routes import router
from app.config import get_settings
from app.graph.workflow import build_graph
from app.ingestion.service import ingest_file
from app.retrieval.hybrid import HybridRetriever


def _index_documents() -> None:
    settings = get_settings()
    settings.documents_path.mkdir(parents=True, exist_ok=True)
    settings.chroma_path.mkdir(parents=True, exist_ok=True)

    for path in settings.documents_path.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".pdf", ".txt", ".md", ".markdown"}:
            ingest_file(path, source_name=path.name)


def _attach_runtime(app: FastAPI, checkpointer) -> None:
    retriever = HybridRetriever()
    app.state.retriever = retriever
    app.state.graph = build_graph(retriever, checkpointer)
    app.state.checkpointer = checkpointer
    app.state.rate_limiter = RateLimiter(get_settings().rate_limit_per_minute)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    _index_documents()

    if settings.database_url:
        from langgraph.checkpoint.postgres import PostgresSaver

        with PostgresSaver.from_conn_string(settings.database_url) as checkpointer:
            checkpointer.setup()
            _attach_runtime(app, checkpointer)
            yield
        return

    _attach_runtime(app, InMemorySaver())
    yield


settings = get_settings()
app = FastAPI(
    title="CloudPilot RAG",
    description="AWS knowledge assistant powered by LangGraph, ChromaDB and hybrid retrieval.",
    version="0.1.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-API-Key"],
)
app.include_router(router)
