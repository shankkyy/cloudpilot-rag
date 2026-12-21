import re

from rank_bm25 import BM25Okapi
from langchain_core.documents import Document


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z0-9_]+", text.lower())


class BM25Index:
    def __init__(self) -> None:
        self.documents: list[Document] = []
        self.index: BM25Okapi | None = None

    def rebuild(self, documents: list[Document]) -> None:
        self.documents = documents
        tokenized = [tokenize(doc.page_content) for doc in documents]
        self.index = BM25Okapi(tokenized) if tokenized else None

    def search(self, query: str, k: int) -> list[Document]:
        if not self.index or not self.documents:
            return []

        scores = self.index.get_scores(tokenize(query))
        ranked_indices = sorted(
            range(len(scores)),
            key=lambda idx: scores[idx],
            reverse=True,
        )

        return [
            self.documents[idx]
            for idx in ranked_indices[:k]
            if scores[idx] > 0
        ]
