from langchain_core.documents import Document

from app.ingestion.chunker import split_documents


def test_split_documents_returns_chunks():
    docs = [
        Document(
            page_content=("AWS EC2 cost optimization. " * 100),
            metadata={"source": "sample.md"},
        )
    ]

    chunks = split_documents(docs)

    assert len(chunks) > 1
    assert all(chunk.metadata["source"] == "sample.md" for chunk in chunks)
    assert all("chunk_index" in chunk.metadata for chunk in chunks)
