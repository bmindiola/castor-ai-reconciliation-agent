"""Integration tests for RAG pipeline components."""

from reconciliation_agent.rag.filters import by_doc_type, by_source, by_page_range, combine_filters


class TestFilters:
    def test_by_doc_type(self):
        f = by_doc_type("manual")
        assert f == {"doc_type": {"$eq": "manual"}}

    def test_by_source(self):
        f = by_source("sample.pdf")
        assert f == {"source": {"$eq": "sample.pdf"}}

    def test_by_page_range(self):
        f = by_page_range(1, 5)
        assert "$and" in f
        assert len(f["$and"]) == 2

    def test_combine_filters(self):
        f = combine_filters(by_doc_type("manual"), by_source("sample.pdf"))
        assert "$and" in f
        assert len(f["$and"]) == 2

    def test_combine_single_filter(self):
        f = combine_filters(by_doc_type("manual"))
        assert f == {"doc_type": {"$eq": "manual"}}
