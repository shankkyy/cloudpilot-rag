from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_core.documents import Document


SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md", ".markdown"}


def load_file(path: Path, source_name: str | None = None) -> list[Document]:
    suffix = path.suffix.lower()

    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {suffix}")

    if suffix == ".pdf":
        documents = PyPDFLoader(str(path)).load()
    else:
        documents = TextLoader(str(path), encoding="utf-8").load()

    for doc in documents:
        doc.metadata["source"] = source_name or path.name
        doc.metadata["file_type"] = suffix.lstrip(".")

    return documents
