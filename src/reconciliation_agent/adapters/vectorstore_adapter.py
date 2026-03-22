"""ChromaDB vector store adapter."""

import chromadb

from ..config.settings import Settings
from ..domain.ports import VectorStorePort


class ChromaDBAdapter(VectorStorePort):
    """ChromaDB-backed vector store with metadata filtering support."""

    def __init__(self, settings: Settings) -> None:
        self._client = chromadb.PersistentClient(
            path=settings.chroma_persist_directory,
        )
        self._collection = self._client.get_or_create_collection(
            name="reconciliation_docs",
            metadata={"hnsw:space": "cosine"},
        )

    @property
    def collection(self):
        return self._collection

    async def add_documents(self, texts: list[str], metadatas: list[dict]) -> None:
        ids = [f"doc_{i}_{hash(t) % 10**8}" for i, t in enumerate(texts)]
        self._collection.add(
            documents=texts,
            metadatas=metadatas,
            ids=ids,
        )

    async def similarity_search(
        self, query: str, k: int = 4, filters: dict | None = None
    ) -> list[dict]:
        kwargs: dict = {"query_texts": [query], "n_results": k}
        if filters:
            kwargs["where"] = filters

        results = self._collection.query(**kwargs)

        documents = []
        for i in range(len(results["documents"][0])):
            documents.append(
                {
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if results["distances"] else None,
                }
            )
        return documents
