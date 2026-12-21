import hashlib
from pathlib import Path

from app.ingestion.chunker import split_documents
from app.ingestion.loaders import load_file
from app.retrieval.vector_store import get_vector_store


def ingest_file(path: Path, source_name: str | None = None) -> int:
    documents = load_file(path, source_name=source_name)
    chunks = split_documents(documents)

    if not chunks:
        return 0

    ids = []
    for index, chunk in enumerate(chunks):
        source = str(chunk.metadata.get("source", path.name))
        identity = f"{source}|{index}|{chunk.page_content}"
        chunk_id = hashlib.sha256(identity.encode("utf-8")).hexdigest()
        chunk.metadata["chunk_id"] = chunk_id
        ids.append(chunk_id)

    # Deterministic IDs make repeated ingestion of the same source idempotent.
    get_vector_store().add_documents(documents=chunks, ids=ids)
    return len(chunks)
