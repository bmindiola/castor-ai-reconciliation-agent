"""Pure business logic - no framework dependencies."""

from decimal import Decimal, ROUND_HALF_UP

from .models import (
    OrderData,
    ReconciliationResult,
    Region,
    TaxDiscrepancy,
    TaxRate,
)

# Tax rates by region (LATAM focus)
TAX_RATES: dict[Region, TaxRate] = {
    Region.MEXICO: TaxRate(region=Region.MEXICO, rate=Decimal("0.16"), name="IVA"),
    Region.COLOMBIA: TaxRate(region=Region.COLOMBIA, rate=Decimal("0.19"), name="IVA"),
    Region.CHILE: TaxRate(region=Region.CHILE, rate=Decimal("0.19"), name="IVA"),
    Region.PERU: TaxRate(region=Region.PERU, rate=Decimal("0.18"), name="IGV"),
    Region.ARGENTINA: TaxRate(region=Region.ARGENTINA, rate=Decimal("0.21"), name="IVA"),
}

TOLERANCE = Decimal("0.01")


def get_tax_rate(region: Region) -> TaxRate:
    if region not in TAX_RATES:
        raise ValueError(f"No tax rate configured for region: {region.value}")
    return TAX_RATES[region]


def calculate_expected_tax(amount: Decimal, region: Region) -> Decimal:
    rate = get_tax_rate(region)
    return (amount * rate.rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def check_tax_discrepancy(order: OrderData) -> TaxDiscrepancy | None:
    expected_tax = calculate_expected_tax(order.amount, order.region)
    difference = (order.tax_amount - expected_tax).copy_abs()

    if difference > TOLERANCE:
        tax_info = get_tax_rate(order.region)
        return TaxDiscrepancy(
            order_id=order.order_id,
            expected_tax=expected_tax,
            actual_tax=order.tax_amount,
            difference=difference,
            region=order.region,
            tax_name=tax_info.name,
            description=(
                f"Tax discrepancy on order {order.order_id}: "
                f"expected {tax_info.name} {expected_tax} ({tax_info.rate * 100}%), "
                f"got {order.tax_amount}. Difference: {difference}"
            ),
        )
    return None


def reconcile_order(order: OrderData) -> ReconciliationResult:
    result = ReconciliationResult(order_id=order.order_id)

    tax_disc = check_tax_discrepancy(order)
    if tax_disc:
        result.add_discrepancy(tax_disc)

    # Check total consistency
    expected_total = order.amount + order.tax_amount
    if (order.total - expected_total).copy_abs() > TOLERANCE:
        result.add_discrepancy(
            TaxDiscrepancy(
                order_id=order.order_id,
                expected_tax=expected_total,
                actual_tax=order.total,
                difference=(order.total - expected_total).copy_abs(),
                region=order.region,
                tax_name="TOTAL",
                description=(
                    f"Total mismatch on order {order.order_id}: "
                    f"amount({order.amount}) + tax({order.tax_amount}) = {expected_total}, "
                    f"but total is {order.total}"
                ),
            )
        )

    if result.is_reconciled:
        result.summary = f"Order {order.order_id} reconciled successfully. No discrepancies found."
    else:
        result.summary = (
                f"Order {order.order_id} has {len(result.discrepancies)} discrepancy(ies). "
                + " | ".join(d.description for d in result.discrepancies)
        )

    return result
