"""Inspect and seed ChromaDB.

Usage:
    python3 scripts/chroma_inspect.py inspect              # Show all chunks
    python3 scripts/chroma_inspect.py seed                 # Index sample data
    python3 scripts/chroma_inspect.py search "IVA"         # Search (no filter)
    python3 scripts/chroma_inspect.py search "IVA" 2024    # Search filtered by year
    python3 scripts/chroma_inspect.py clear                # Delete all chunks
"""

import asyncio
import json
import sys

from reconciliation_agent.adapters.vectorstore_adapter import ChromaDBAdapter
from reconciliation_agent.config.settings import get_settings

settings = get_settings()
vectorstore = ChromaDBAdapter(settings)

# Realistic ERP documents with rich metadata for filtering demo
SEED_DOCUMENTS = [
    # -- 2024 documents --
    {
        "text": (
            "Reconciliation Policy 2024 - Latin America. "
            "Tax rates effective January 2024: "
            "Mexico IVA 16%, Colombia IVA 19%, Chile IVA 19%, "
            "Peru IGV 18%, Argentina IVA 21%. "
            "All logistics invoices must be reconciled within 5 business days."
        ),
        "metadata": {"doc_type": "policy", "year": 2024, "region": "LATAM", "source": "policy_2024.pdf"},
    },
    {
        "text": (
            "Q3 2024 Reconciliation Report - Colombia. "
            "Total invoices processed: 1,247. Discrepancies found: 83 (6.7%). "
            "Most common issue: IVA miscalculation on cross-border shipments. "
            "Carrier Servientrega accounted for 40% of discrepancies. "
            "Average discrepancy amount: 255 COP."
        ),
        "metadata": {"doc_type": "report", "year": 2024, "region": "CO", "source": "q3_2024_co_report.pdf"},
    },
    {
        "text": (
            "Q3 2024 Reconciliation Report - Mexico. "
            "Total invoices processed: 2,103. Discrepancies found: 42 (2.0%). "
            "IVA compliance rate improved to 98% after automated validation. "
            "FedEx MX invoices showed consistent accuracy."
        ),
        "metadata": {"doc_type": "report", "year": 2024, "region": "MX", "source": "q3_2024_mx_report.pdf"},
    },
    {
        "text": (
            "Carrier SLA Agreement 2024 - Servientrega Colombia. "
            "Invoice accuracy requirement: 99.5%. "
            "Penalty for tax discrepancies above 1%: 2% of invoice total. "
            "Reconciliation disputes must be raised within 30 days of invoice date."
        ),
        "metadata": {"doc_type": "contract", "year": 2024, "region": "CO", "source": "sla_servientrega_2024.pdf"},
    },
    {
        "text": (
            "ERP Integration Guide 2024. "
            "The reconciliation agent connects to SQL Server via the ERP adapter. "
            "Supported queries: get_order(order_id), search_orders(query), get_orders_by_region(region). "
            "Tax discrepancy calculation compares invoice tax against expected regional rate. "
            "Tolerance threshold: 0.01 currency units."
        ),
        "metadata": {"doc_type": "manual", "year": 2024, "region": "LATAM", "source": "erp_guide_2024.pdf"},
    },
    {
        "text": (
            "Escalation Procedure 2024. "
            "Discrepancy under 1%: automatic resolution. "
            "Discrepancy 1-5%: analyst review within 48 hours. "
            "Discrepancy over 5%: supervisor escalation, carrier notified. "
            "All escalations tracked in ticket system with SLA of 5 business days."
        ),
        "metadata": {"doc_type": "policy", "year": 2024, "region": "LATAM", "source": "escalation_2024.pdf"},
    },
    # -- 2023 documents (should be filtered out when querying 2024) --
    {
        "text": (
            "Reconciliation Policy 2023 - Latin America. "
            "Tax rates effective January 2023: "
            "Mexico IVA 16%, Colombia IVA 19%, Chile IVA 19%, "
            "Peru IGV 18%, Argentina IVA 21%. "
            "DEPRECATED: This policy was superseded by the 2024 version."
        ),
        "metadata": {"doc_type": "policy", "year": 2023, "region": "LATAM", "source": "policy_2023.pdf"},
    },
    {
        "text": (
            "Q4 2023 Reconciliation Report - Colombia. "
            "Total invoices processed: 987. Discrepancies found: 156 (15.8%). "
            "High discrepancy rate due to manual tax calculation process. "
            "Recommendation: implement automated tax validation for 2024."
        ),
        "metadata": {"doc_type": "report", "year": 2023, "region": "CO", "source": "q4_2023_co_report.pdf"},
    },
    {
        "text": (
            "Carrier SLA Agreement 2023 - Servientrega Colombia. "
            "Invoice accuracy requirement: 98%. "
            "No penalty clause for tax discrepancies. "
            "SUPERSEDED by 2024 agreement with stricter terms."
        ),
        "metadata": {"doc_type": "contract", "year": 2023, "region": "CO", "source": "sla_servientrega_2023.pdf"},
    },
]


def inspect() -> None:
    collection = vectorstore.collection
    data = collection.get(include=["documents", "metadatas"])

    if not data["ids"]:
        print("ChromaDB is empty. Run 'python3 scripts/chroma_inspect.py seed' to add sample data.")
        return

    print(f"Total chunks: {len(data['ids'])}\n")
    for i, doc_id in enumerate(data["ids"]):
        print(f"--- Chunk {i + 1} [{doc_id}] ---")
        print(f"Metadata: {json.dumps(data['metadatas'][i], indent=2)}")
        print(f"Content:  {data['documents'][i][:150]}...")
        print()


async def seed() -> None:
    for item in SEED_DOCUMENTS:
        await vectorstore.add_documents([item["text"]], [item["metadata"]])
    print(f"Indexed {len(SEED_DOCUMENTS)} documents into ChromaDB.")
    print("\nMetadata fields available for filtering:")
    print("  - doc_type: policy, report, contract, manual")
    print("  - year: 2023, 2024")
    print("  - region: LATAM, CO, MX")


async def search(query: str, year: int | None = None) -> None:
    filters = None
    if year:
        filters = {"year": {"$eq": year}}
        print(f"Filter: year == {year}\n")

    results = await vectorstore.similarity_search(query, k=3, filters=filters)
    if not results:
        print("No results found.")
        return

    print(f"Results for: '{query}'\n")
    for i, doc in enumerate(results):
        print(f"--- Result {i + 1} (distance: {doc['distance']:.4f}) ---")
        print(f"Metadata: {json.dumps(doc['metadata'], indent=2)}")
        print(f"Content:  {doc['content'][:200]}")
        print()


def clear() -> None:
    collection = vectorstore.collection
    ids = collection.get()["ids"]
    if ids:
        collection.delete(ids=ids)
        print(f"Deleted {len(ids)} chunks.")
    else:
        print("ChromaDB is already empty.")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    command = sys.argv[1]

    if command == "inspect":
        inspect()
    elif command == "seed":
        asyncio.run(seed())
    elif command == "search" and len(sys.argv) > 2:
        year_filter = int(sys.argv[3]) if len(sys.argv) > 3 else None
        asyncio.run(search(sys.argv[2], year_filter))
    elif command == "clear":
        clear()
    else:
        print(__doc__)
        sys.exit(1)
