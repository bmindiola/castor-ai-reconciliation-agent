"""RAG pipeline - retrieve relevant docs and generate grounded responses."""

import logging

from ..adapters.llm_adapter import LangChainLLMAdapter
from ..adapters.vectorstore_adapter import ChromaDBAdapter

logger = logging.getLogger(__name__)

RAG_PROMPT_TEMPLATE = """Answer the question based on the following context from documentation.
If the context doesn't contain enough information, say so clearly.

Context:
{context}

Question: {question}

Provide a clear, structured answer. Cite the source documents when possible."""


class RAGPipeline:
    """Retrieval-Augmented Generation pipeline."""

    def __init__(
            self, vectorstore: ChromaDBAdapter, llm: LangChainLLMAdapter, k: int = 3
    ) -> None:
        self._vectorstore = vectorstore
        self._llm = llm
        self._k = k

    async def query(
            self, question: str, filters: dict | None = None
    ) -> dict:
        """Run RAG: retrieve relevant docs, then generate answer with sources."""
        docs = await self._vectorstore.similarity_search(
            query=question, k=self._k, filters=filters
        )

        if not docs:
            return {
                "answer": "No relevant documentation found for your query.",
                "sources": [],
            }

        context = "\n\n---\n\n".join(
            f"[Source: {d['metadata'].get('source', 'unknown')}, "
            f"Page: {d['metadata'].get('page', 'N/A')}]\n{d['content']}"
            for d in docs
        )

        prompt = RAG_PROMPT_TEMPLATE.format(context=context, question=question)
        answer = await self._llm.invoke(prompt)

        sources = [
            {
                "source": d["metadata"].get("source", "unknown"),
                "page": d["metadata"].get("page"),
                "relevance": 1 - d.get("distance", 0) if d.get("distance") is not None else None,
            }
            for d in docs
        ]

        return {"answer": answer, "sources": sources}
