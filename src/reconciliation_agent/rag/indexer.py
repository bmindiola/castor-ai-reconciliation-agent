"""Document indexer - loads, chunks, and indexes documents into the vector store."""

import logging
from pathlib import Path

from ..adapters.document_loader import DocumentLoader
from ..adapters.vectorstore_adapter import ChromaDBAdapter

logger = logging.getLogger(__name__)


class Indexer:
    """Indexes documents into ChromaDB with metadata enrichment."""

    def __init__(self, vectorstore: ChromaDBAdapter) -> None:
        self._vectorstore = vectorstore
        self._loader = DocumentLoader()

    async def index_pdf(self, file_path: str | Path, extra_metadata: dict | None = None) -> int:
        """Load, chunk, and index a PDF file. Returns number of chunks indexed."""
        chunks = self._loader.load_pdf(file_path)

        if extra_metadata:
            for chunk in chunks:
                chunk["metadata"].update(extra_metadata)

        texts = [c["content"] for c in chunks]
        metadatas = [c["metadata"] for c in chunks]

        await self._vectorstore.add_documents(texts, metadatas)
        logger.info("Indexed %d chunks from %s", len(chunks), file_path)
        return len(chunks)

    async def index_text(
        self, text: str, metadata: dict | None = None
    ) -> int:
        """Index raw text. Returns number of chunks indexed."""
        chunks = self._loader.load_text(text, metadata)

        texts = [c["content"] for c in chunks]
        metadatas = [c["metadata"] for c in chunks]

        await self._vectorstore.add_documents(texts, metadatas)
        logger.info("Indexed %d chunks from text input", len(chunks))
        return len(chunks)
