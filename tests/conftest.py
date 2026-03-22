"""Shared test fixtures."""

import pytest
from datetime import datetime
from decimal import Decimal
from unittest.mock import AsyncMock, MagicMock

from fastapi.testclient import TestClient

from reconciliation_agent.adapters.erp_adapter import MockERPAdapter
from reconciliation_agent.config.settings import Settings
from reconciliation_agent.domain.models import OrderData, OrderStatus, Region


@pytest.fixture
def settings():
    return Settings(
        openai_api_key="test-key",
        app_env="test",
        log_level="DEBUG",
    )


@pytest.fixture
def erp_adapter():
    return MockERPAdapter()


@pytest.fixture
def sample_order():
    return OrderData(
        order_id="TEST-001",
        invoice_number="INV-TEST-001",
        customer="Test Corp",
        region=Region.MEXICO,
        amount=Decimal("10000.00"),
        tax_amount=Decimal("1600.00"),  # Correct: 16% IVA
        total=Decimal("11600.00"),
        currency="MXN",
        status=OrderStatus.DELIVERED,
        created_at=datetime(2024, 1, 1),
    )


@pytest.fixture
def order_with_discrepancy():
    return OrderData(
        order_id="TEST-002",
        invoice_number="INV-TEST-002",
        customer="Discrepancy Corp",
        region=Region.COLOMBIA,
        amount=Decimal("5000.00"),
        tax_amount=Decimal("800.00"),  # Wrong: should be 19% = 950.00
        total=Decimal("5800.00"),
        currency="COP",
        status=OrderStatus.SHIPPED,
        created_at=datetime(2024, 2, 1),
    )


@pytest.fixture
def mock_llm():
    llm = AsyncMock()
    llm.invoke.return_value = "Mock LLM response"
    llm.stream.return_value = iter(["Mock ", "LLM ", "response"])
    return llm


@pytest.fixture
def test_client(settings):
    """Create a test client with mocked dependencies."""
    from reconciliation_agent.main import create_app

    app = create_app()
    return TestClient(app)
