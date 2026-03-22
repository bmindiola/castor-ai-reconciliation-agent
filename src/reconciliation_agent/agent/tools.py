"""Agent tools - LangChain @tool definitions with adapter injection via closure."""

import json

from langchain_core.tools import tool

from ..adapters.erp_adapter import MockERPAdapter
from ..adapters.vectorstore_adapter import ChromaDBAdapter
from ..domain.services import (
    calculate_expected_tax,
    get_tax_rate,
    reconcile_order,
)


def create_tools(erp: MockERPAdapter, vectorstore: ChromaDBAdapter | None = None):
    """Create agent tools with injected dependencies."""

    @tool
    async def get_erp_data(order_id: str) -> str:
        """Retrieve order data from the ERP system by order ID.

        Use this tool when you need to look up details about a specific shipment or invoice.
        Returns order information including amounts, taxes, region, and status.

        Args:
            order_id: The order identifier (e.g., "4402")
        """
        order = await erp.get_order(order_id)
        if not order:
            return f"Order {order_id} not found in ERP system."

        return (
            f"Order ID: {order.order_id}\n"
            f"Invoice: {order.invoice_number}\n"
            f"Customer: {order.customer}\n"
            f"Region: {order.region.value}\n"
            f"Amount: {order.amount} {order.currency}\n"
            f"Tax: {order.tax_amount} {order.currency}\n"
            f"Total: {order.total} {order.currency}\n"
            f"Status: {order.status.value}\n"
            f"Carrier: {order.carrier}\n"
            f"Tracking: {order.tracking_number}\n"
            f"Created: {order.created_at.isoformat()}\n"
            f"Shipped: {order.shipped_at.isoformat() if order.shipped_at else 'N/A'}"
        )

    @tool
    async def calculate_tax_discrepancy(order_id: str) -> str:
        """Calculate tax discrepancy for a given order by comparing expected vs actual tax.

        Use this tool after retrieving order data to check if the tax amounts are correct
        based on the regional tax rates (IVA/IGV).

        Args:
            order_id: The order identifier to check for tax discrepancies
        """
        order = await erp.get_order(order_id)
        if not order:
            return f"Order {order_id} not found in ERP system."

        result = reconcile_order(order)

        if result.is_reconciled:
            tax_info = get_tax_rate(order.region)
            expected = calculate_expected_tax(order.amount, order.region)
            return (
                f"Order {order_id} is correctly reconciled.\n"
                f"Region: {order.region.value} ({tax_info.name} {tax_info.rate * 100}%)\n"
                f"Base amount: {order.amount}\n"
                f"Expected tax: {expected}\n"
                f"Actual tax: {order.tax_amount}\n"
                f"No discrepancies found."
            )

        lines = [f"DISCREPANCIES FOUND for order {order_id}:"]
        for d in result.discrepancies:
            lines.append(
                f"- {d.tax_name}: expected {d.expected_tax}, "
                f"actual {d.actual_tax}, difference {d.difference}"
            )
        lines.append(f"\nSummary: {result.summary}")
        return "\n".join(lines)

    @tool
    async def search_orders(query: str) -> str:
        """Search for orders in the ERP system by customer name, carrier, or order ID.

        Use this tool when the user asks about orders but doesn't provide a specific order ID.

        Args:
            query: Search term (customer name, carrier, or partial order ID)
        """
        orders = await erp.search_orders(query)
        if not orders:
            return f"No orders found matching '{query}'."

        lines = [f"Found {len(orders)} order(s):"]
        for o in orders:
            lines.append(
                f"- Order {o.order_id} | {o.customer} | "
                f"{o.region.value} | {o.amount} {o.currency} | {o.status.value}"
            )
        return "\n".join(lines)

    @tool
    async def search_documentation(query: str, year: int | None = None, region: str | None = None, doc_type: str | None = None) -> str:
        """Search internal documentation (policies, reports, contracts, manuals) using RAG.

        Use this tool when the user asks about policies, procedures, carrier SLAs,
        reconciliation reports, or any operational documentation.
        Supports metadata filtering to avoid noise from outdated documents.

        Args:
            query: The search query (e.g., "escalation procedure", "Colombia discrepancy rate")
            year: Filter by document year (e.g., 2024) to get current policies only
            region: Filter by region code (e.g., "CO", "MX", "LATAM")
            doc_type: Filter by document type: "policy", "report", "contract", "manual"
        """
        if not vectorstore:
            return "Documentation search is not available."

        filters: dict | None = None
        conditions = []

        if year:
            conditions.append({"year": {"$eq": year}})
        if region:
            conditions.append({"region": {"$eq": region}})
        if doc_type:
            conditions.append({"doc_type": {"$eq": doc_type}})

        if len(conditions) == 1:
            filters = conditions[0]
        elif len(conditions) > 1:
            filters = {"$and": conditions}

        results = await vectorstore.similarity_search(query, k=3, filters=filters)

        if not results:
            filter_desc = []
            if year:
                filter_desc.append(f"year={year}")
            if region:
                filter_desc.append(f"region={region}")
            if doc_type:
                filter_desc.append(f"doc_type={doc_type}")
            filter_str = f" (filters: {', '.join(filter_desc)})" if filter_desc else ""
            return f"No documentation found for '{query}'{filter_str}."

        lines = [f"Found {len(results)} relevant document(s):\n"]
        for i, doc in enumerate(results):
            meta = doc["metadata"]
            lines.append(
                f"--- Source: {meta.get('source', 'unknown')} | "
                f"Year: {meta.get('year', 'N/A')} | "
                f"Region: {meta.get('region', 'N/A')} | "
                f"Type: {meta.get('doc_type', 'N/A')} ---"
            )
            lines.append(doc["content"])
            lines.append("")
        return "\n".join(lines)

    all_tools = [get_erp_data, calculate_tax_discrepancy, search_orders, search_documentation]
    return all_tools
