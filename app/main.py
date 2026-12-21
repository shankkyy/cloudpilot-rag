from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from app.api.routes import router
from app.config import get_settings
from app.graph.workflow import build_graph
from app.ingestion.service import ingest_file
from app.retrieval.hybrid import HybridRetriever


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    settings.documents_path.mkdir(parents=True, exist_ok=True)
    settings.chroma_path.mkdir(parents=True, exist_ok=True)

    # Index any preloaded files. Deterministic chunk IDs make this safe to repeat.
    for path in settings.documents_path.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".pdf", ".txt", ".md", ".markdown"}:
            ingest_file(path, source_name=path.name)

    retriever = HybridRetriever()
    graph, checkpointer = build_graph(retriever)

    app.state.retriever = retriever
    app.state.graph = graph
    app.state.checkpointer = checkpointer

    yield


app = FastAPI(
    title="CloudPilot RAG",
    description="AWS knowledge assistant powered by LangGraph, ChromaDB and hybrid retrieval.",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(router)

FRONTEND = Path(__file__).resolve().parent.parent / "frontend" / "index.html"


@app.get("/")
def frontend():
    return FileResponse(FRONTEND)
