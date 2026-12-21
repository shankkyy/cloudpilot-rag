from functools import lru_cache

import chromadb
from langchain_chroma import Chroma

from app.config import get_settings
from app.services.llm import get_embeddings


@lru_cache
def get_vector_store() -> Chroma:
    settings = get_settings()
    settings.chroma_path.mkdir(parents=True, exist_ok=True)

    client = chromadb.PersistentClient(path=str(settings.chroma_path))

    return Chroma(
        client=client,
        collection_name=settings.chroma_collection_name,
        embedding_function=get_embeddings(),
    )
