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

    store = get_vector_store()
    existing = set(store.get(ids=ids).get("ids") or [])
    new_chunks = [chunk for chunk, chunk_id in zip(chunks, ids) if chunk_id not in existing]
    new_ids = [chunk_id for chunk_id in ids if chunk_id not in existing]

    if not new_chunks:
        return 0

    store.add_documents(documents=new_chunks, ids=new_ids)
    return len(new_chunks)
