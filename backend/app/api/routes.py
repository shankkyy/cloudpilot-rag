import json
import logging
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage

from app.api.deps import enforce_rate_limit, require_api_key
from app.api.schemas import ChatRequest, ChatResponse, UploadResponse
from app.config import get_settings
from app.ingestion.loaders import SUPPORTED_EXTENSIONS
from app.ingestion.service import ingest_file

logger = logging.getLogger(__name__)
router = APIRouter()
protected = [Depends(require_api_key), Depends(enforce_rate_limit)]


@router.get("/health")
def health(request: Request):
    try:
        request.app.state.retriever.vector_store.get(limit=1)
    except Exception:
        logger.exception("Health check failed")
        raise HTTPException(status_code=503, detail="Service unavailable")
    return {"status": "ok", "service": "cloudpilot-rag"}


@router.post("/documents/upload", response_model=UploadResponse, dependencies=protected)
def upload_document(request: Request, file: UploadFile = File(...)):
    settings = get_settings()
    original_name = Path(file.filename or "upload").name
    suffix = Path(original_name).suffix.lower()

    if suffix not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {sorted(SUPPORTED_EXTENSIONS)}",
        )

    content = file.file.read()
    max_bytes = settings.max_upload_mb * 1024 * 1024

    if len(content) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds {settings.max_upload_mb} MB limit.",
        )

    upload_dir = settings.documents_path / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    saved_path = upload_dir / f"{uuid4().hex}_{original_name}"
    saved_path.write_bytes(content)

    try:
        count = ingest_file(saved_path, source_name=original_name)
        request.app.state.retriever.refresh()
    except Exception as exc:
        logger.exception("Document ingest failed")
        saved_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=f"Could not ingest document: {exc}")

    return UploadResponse(
        filename=original_name,
        chunks_indexed=count,
        message="Document indexed successfully.",
    )


@router.post("/chat", response_model=ChatResponse, dependencies=protected)
def chat(payload: ChatRequest, request: Request):
    graph = request.app.state.graph

    try:
        result = graph.invoke(
            {"messages": [HumanMessage(content=payload.question)]},
            config={"configurable": {"thread_id": payload.session_id}},
        )
    except Exception:
        logger.exception("Chat failed")
        raise HTTPException(status_code=500, detail="Chat failed")

    answer_message = result["messages"][-1]
    answer = answer_message.content
    if not isinstance(answer, str):
        answer = str(answer)

    return ChatResponse(
        session_id=payload.session_id,
        answer=answer,
        sources=result.get("sources", []),
    )


@router.post("/chat/stream", dependencies=protected)
def chat_stream(payload: ChatRequest, request: Request):
    graph = request.app.state.graph

    def event_stream():
        try:
            for mode, data in graph.stream(
                {"messages": [HumanMessage(content=payload.question)]},
                config={"configurable": {"thread_id": payload.session_id}},
                stream_mode=["messages", "updates"],
            ):
                if mode == "updates" and "retrieve" in data:
                    sources = data["retrieve"].get("sources", [])
                    yield f"event: sources\ndata: {json.dumps(sources)}\n\n"
                elif mode == "messages":
                    chunk, meta = data
                    if meta.get("langgraph_node") == "generate" and chunk.text:
                        yield f"event: token\ndata: {json.dumps({'text': chunk.text})}\n\n"
            yield "event: done\ndata: {}\n\n"
        except Exception:
            logger.exception("Chat stream failed")
            yield f"event: error\ndata: {json.dumps({'detail': 'Chat failed'})}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
