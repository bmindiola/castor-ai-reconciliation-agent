"""Pure domain entities - no framework dependencies."""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum


class DiscrepancyType(Enum):
    TAX_MISMATCH = "tax_mismatch"
    AMOUNT_MISMATCH = "amount_mismatch"
    MISSING_INVOICE = "missing_invoice"
    DUPLICATE_CHARGE = "duplicate_charge"
    CURRENCY_MISMATCH = "currency_mismatch"


class OrderStatus(Enum):
    PENDING = "pending"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class Region(Enum):
    MEXICO = "MX"
    COLOMBIA = "CO"
    CHILE = "CL"
    PERU = "PE"
    ARGENTINA = "AR"


@dataclass(frozen=True)
class TaxRate:
    region: Region
    rate: Decimal
    name: str  # e.g. "IVA", "IGV"


@dataclass(frozen=True)
class OrderData:
    order_id: str
    invoice_number: str
    customer: str
    region: Region
    amount: Decimal
    tax_amount: Decimal
    total: Decimal
    currency: str
    status: OrderStatus
    created_at: datetime
    shipped_at: datetime | None = None
    carrier: str = ""
    tracking_number: str = ""


@dataclass(frozen=True)
class TaxDiscrepancy:
    order_id: str
    expected_tax: Decimal
    actual_tax: Decimal
    difference: Decimal
    region: Region
    tax_name: str
    description: str


@dataclass
class ReconciliationResult:
    order_id: str
    discrepancies: list[TaxDiscrepancy] = field(default_factory=list)
    is_reconciled: bool = True
    summary: str = ""
    checked_at: datetime = field(default_factory=datetime.now)

    def add_discrepancy(self, discrepancy: TaxDiscrepancy) -> None:
        self.discrepancies.append(discrepancy)
        self.is_reconciled = False
