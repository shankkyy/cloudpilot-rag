from collections import defaultdict
from threading import RLock

from langchain_core.documents import Document

from app.config import get_settings
from app.retrieval.bm25 import BM25Index
from app.retrieval.vector_store import get_vector_store


def document_key(doc: Document) -> str:
    return str(
        doc.metadata.get("chunk_id")
        or (
            str(doc.metadata.get("source", ""))
            + "|"
            + str(doc.metadata.get("page", ""))
            + "|"
            + doc.page_content
        )
    )


class HybridRetriever:
    """Combines vector and BM25 rankings using reciprocal rank fusion."""

    def __init__(self) -> None:
        self.vector_store = get_vector_store()
        self.bm25 = BM25Index()
        self._lock = RLock()
        self.refresh()

    def refresh(self) -> None:
        # Chroma persists documents; rebuild the lightweight BM25 index from it.
        with self._lock:
            stored = self.vector_store.get(include=["documents", "metadatas"])
            documents = []
            for content, metadata in zip(
                stored.get("documents") or [],
                stored.get("metadatas") or [],
            ):
                if content:
                    documents.append(
                        Document(page_content=content, metadata=metadata or {})
                    )
            self.bm25.rebuild(documents)

    def retrieve(self, query: str) -> list[Document]:
        settings = get_settings()

        with self._lock:
            vector_hits = self.vector_store.similarity_search(
                query,
                k=settings.vector_top_k,
            )
            keyword_hits = self.bm25.search(query, settings.bm25_top_k)

        # Reciprocal Rank Fusion: combine rankings without comparing unlike scores.
        fused_scores: dict[str, float] = defaultdict(float)
        documents_by_key: dict[str, Document] = {}
        rrf_constant = 60

        for ranked_docs in (vector_hits, keyword_hits):
            for rank, doc in enumerate(ranked_docs, start=1):
                key = document_key(doc)
                fused_scores[key] += 1.0 / (rrf_constant + rank)
                documents_by_key[key] = doc

        ordered_keys = sorted(
            fused_scores,
            key=fused_scores.get,
            reverse=True,
        )

        return [
            documents_by_key[key]
            for key in ordered_keys[: settings.final_top_k]
        ]
