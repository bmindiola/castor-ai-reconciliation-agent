"""Metadata filter builders for ChromaDB queries."""


def by_doc_type(doc_type: str) -> dict:
    """Filter documents by type (e.g., 'manual', 'policy')."""
    return {"doc_type": {"$eq": doc_type}}


def by_source(source: str) -> dict:
    """Filter documents by source file path."""
    return {"source": {"$eq": source}}


def by_page_range(start: int, end: int) -> dict:
    """Filter documents by page range."""
    return {"$and": [{"page": {"$gte": start}}, {"page": {"$lte": end}}]}


def combine_filters(*filters: dict) -> dict:
    """Combine multiple filters with $and."""
    if len(filters) == 1:
        return filters[0]
    return {"$and": list(filters)}
