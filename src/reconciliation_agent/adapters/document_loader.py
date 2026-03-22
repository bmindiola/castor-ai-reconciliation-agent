"""PDF document loader with chunking for RAG pipeline."""

from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


class DocumentLoader:
    """Loads and chunks PDF documents for indexing."""

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200) -> None:
        self._splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    def load_pdf(self, file_path: str | Path) -> list[dict]:
        """Load a PDF and return chunked documents with metadata."""
        loader = PyPDFLoader(str(file_path))
        pages = loader.load()

        chunks = self._splitter.split_documents(pages)

        return [
            {
                "content": chunk.page_content,
                "metadata": {
                    "source": str(file_path),
                    "page": chunk.metadata.get("page", 0),
                    "chunk_index": i,
                    "doc_type": "manual",
                },
            }
            for i, chunk in enumerate(chunks)
        ]

    def load_text(self, text: str, metadata: dict | None = None) -> list[dict]:
        """Chunk raw text with optional metadata."""
        chunks = self._splitter.split_text(text)
        base_meta = metadata or {}
        return [
            {
                "content": chunk,
                "metadata": {**base_meta, "chunk_index": i},
            }
            for i, chunk in enumerate(chunks)
        ]
