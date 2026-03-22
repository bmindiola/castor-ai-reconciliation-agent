"""Tests for agent tools."""

import pytest

from reconciliation_agent.adapters.erp_adapter import MockERPAdapter
from reconciliation_agent.agent.tools import create_tools


@pytest.fixture
def tools():
    erp = MockERPAdapter()
    return create_tools(erp)


@pytest.fixture
def get_erp_data(tools):
    return tools[0]


@pytest.fixture
def calculate_tax(tools):
    return tools[1]


@pytest.fixture
def search(tools):
    return tools[2]


class TestGetERPData:
    @pytest.mark.asyncio
    async def test_existing_order(self, get_erp_data):
        result = await get_erp_data.ainvoke({"order_id": "4402"})
        assert "4402" in result
        assert "TransCargo Colombia" in result
        assert "CO" in result

    @pytest.mark.asyncio
    async def test_nonexistent_order(self, get_erp_data):
        result = await get_erp_data.ainvoke({"order_id": "9999"})
        assert "not found" in result


class TestCalculateTaxDiscrepancy:
    @pytest.mark.asyncio
    async def test_order_with_discrepancy(self, calculate_tax):
        result = await calculate_tax.ainvoke({"order_id": "4402"})
        assert "DISCREPANCIES FOUND" in result
        assert "4402" in result

    @pytest.mark.asyncio
    async def test_order_without_discrepancy(self, calculate_tax):
        result = await calculate_tax.ainvoke({"order_id": "4401"})
        assert "correctly reconciled" in result

    @pytest.mark.asyncio
    async def test_nonexistent_order(self, calculate_tax):
        result = await calculate_tax.ainvoke({"order_id": "9999"})
        assert "not found" in result


class TestSearchOrders:
    @pytest.mark.asyncio
    async def test_search_by_customer(self, search):
        result = await search.ainvoke({"query": "TransCargo"})
        assert "4402" in result

    @pytest.mark.asyncio
    async def test_search_no_results(self, search):
        result = await search.ainvoke({"query": "nonexistent"})
        assert "No orders found" in result
