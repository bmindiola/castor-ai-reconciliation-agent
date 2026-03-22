"""Tests for domain models and business logic."""

from decimal import Decimal

from reconciliation_agent.domain.models import (
    ReconciliationResult,
    Region,
    TaxDiscrepancy,
)
from reconciliation_agent.domain.services import (
    calculate_expected_tax,
    check_tax_discrepancy,
    get_tax_rate,
    reconcile_order,
)


class TestTaxRates:
    def test_mexico_rate(self):
        rate = get_tax_rate(Region.MEXICO)
        assert rate.rate == Decimal("0.16")
        assert rate.name == "IVA"

    def test_colombia_rate(self):
        rate = get_tax_rate(Region.COLOMBIA)
        assert rate.rate == Decimal("0.19")

    def test_peru_rate(self):
        rate = get_tax_rate(Region.PERU)
        assert rate.rate == Decimal("0.18")
        assert rate.name == "IGV"

    def test_argentina_rate(self):
        rate = get_tax_rate(Region.ARGENTINA)
        assert rate.rate == Decimal("0.21")


class TestCalculateExpectedTax:
    def test_mexico_tax(self):
        tax = calculate_expected_tax(Decimal("10000"), Region.MEXICO)
        assert tax == Decimal("1600.00")

    def test_colombia_tax(self):
        tax = calculate_expected_tax(Decimal("5000"), Region.COLOMBIA)
        assert tax == Decimal("950.00")

    def test_peru_tax(self):
        tax = calculate_expected_tax(Decimal("6200"), Region.PERU)
        assert tax == Decimal("1116.00")


class TestCheckTaxDiscrepancy:
    def test_no_discrepancy(self, sample_order):
        result = check_tax_discrepancy(sample_order)
        assert result is None

    def test_discrepancy_found(self, order_with_discrepancy):
        result = check_tax_discrepancy(order_with_discrepancy)
        assert result is not None
        assert result.order_id == "TEST-002"
        assert result.expected_tax == Decimal("950.00")
        assert result.actual_tax == Decimal("800.00")
        assert result.difference == Decimal("150.00")


class TestReconcileOrder:
    def test_reconciled_order(self, sample_order):
        result = reconcile_order(sample_order)
        assert result.is_reconciled is True
        assert len(result.discrepancies) == 0

    def test_order_with_discrepancy(self, order_with_discrepancy):
        result = reconcile_order(order_with_discrepancy)
        assert result.is_reconciled is False
        assert len(result.discrepancies) >= 1

    def test_reconciliation_result_add_discrepancy(self):
        result = ReconciliationResult(order_id="TEST")
        assert result.is_reconciled is True

        result.add_discrepancy(
            TaxDiscrepancy(
                order_id="TEST",
                expected_tax=Decimal("100"),
                actual_tax=Decimal("80"),
                difference=Decimal("20"),
                region=Region.MEXICO,
                tax_name="IVA",
                description="Test discrepancy",
            )
        )
        assert result.is_reconciled is False
        assert len(result.discrepancies) == 1
