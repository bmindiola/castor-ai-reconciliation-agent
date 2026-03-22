"""Mock ERP adapter simulating SQL Server data source."""

from datetime import datetime
from decimal import Decimal

from ..domain.models import OrderData, OrderStatus, Region
from ..domain.ports import ERPPort

# Simulated ERP database
_MOCK_ORDERS: dict[str, OrderData] = {
    "4401": OrderData(
        order_id="4401",
        invoice_number="INV-2024-4401",
        customer="Logística Norte S.A.",
        region=Region.MEXICO,
        amount=Decimal("15000.00"),
        tax_amount=Decimal("2400.00"),  # Correct: 16% IVA
        total=Decimal("17400.00"),
        currency="MXN",
        status=OrderStatus.DELIVERED,
        created_at=datetime(2024, 11, 1),
        shipped_at=datetime(2024, 11, 3),
        carrier="FedEx MX",
        tracking_number="FX-MX-88001",
    ),
    "4402": OrderData(
        order_id="4402",
        invoice_number="INV-2024-4402",
        customer="TransCargo Colombia",
        region=Region.COLOMBIA,
        amount=Decimal("8500.00"),
        tax_amount=Decimal("1360.00"),  # Wrong: should be 19% = 1615.00
        total=Decimal("9860.00"),
        currency="COP",
        status=OrderStatus.SHIPPED,
        created_at=datetime(2024, 11, 5),
        shipped_at=datetime(2024, 11, 7),
        carrier="Servientrega",
        tracking_number="SRV-CO-55201",
    ),
    "4403": OrderData(
        order_id="4403",
        invoice_number="INV-2024-4403",
        customer="Chile Express Ltda.",
        region=Region.CHILE,
        amount=Decimal("12000.00"),
        tax_amount=Decimal("2280.00"),  # Correct: 19% IVA
        total=Decimal("14280.00"),
        currency="CLP",
        status=OrderStatus.DELIVERED,
        created_at=datetime(2024, 11, 10),
        shipped_at=datetime(2024, 11, 12),
        carrier="Chilexpress",
        tracking_number="CX-CL-99401",
    ),
    "4404": OrderData(
        order_id="4404",
        invoice_number="INV-2024-4404",
        customer="Rápido Perú SAC",
        region=Region.PERU,
        amount=Decimal("6200.00"),
        tax_amount=Decimal("1200.00"),  # Wrong: should be 18% IGV = 1116.00
        total=Decimal("7400.00"),
        currency="PEN",
        status=OrderStatus.PENDING,
        created_at=datetime(2024, 11, 15),
        carrier="Olva Courier",
    ),
    "4405": OrderData(
        order_id="4405",
        invoice_number="INV-2024-4405",
        customer="Carga Argentina SRL",
        region=Region.ARGENTINA,
        amount=Decimal("20000.00"),
        tax_amount=Decimal("4200.00"),  # Correct: 21% IVA
        total=Decimal("24200.00"),
        currency="ARS",
        status=OrderStatus.DELIVERED,
        created_at=datetime(2024, 11, 20),
        shipped_at=datetime(2024, 11, 22),
        carrier="Andreani",
        tracking_number="AND-AR-77301",
    ),
}


class MockERPAdapter(ERPPort):
    """Mock ERP that simulates a SQL Server data source with predefined orders."""

    def __init__(self) -> None:
        self._orders = dict(_MOCK_ORDERS)

    async def get_order(self, order_id: str) -> OrderData | None:
        return self._orders.get(order_id)

    async def search_orders(self, query: str) -> list[OrderData]:
        query_lower = query.lower()
        results = []
        for order in self._orders.values():
            if (
                query_lower in order.order_id.lower()
                or query_lower in order.invoice_number.lower()
                or query_lower in order.customer.lower()
                or query_lower in order.carrier.lower()
            ):
                results.append(order)
        return results

    async def get_orders_by_region(self, region: Region) -> list[OrderData]:
        return [o for o in self._orders.values() if o.region == region]
