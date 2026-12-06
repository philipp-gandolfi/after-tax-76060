import pytest

from after_tax_76060.model import SOCIAL_SECURITY_2025, TARGET, compute, solve


def test_post_tax_is_cash_minus_taxes() -> None:
    r = compute("family", "IL", 90_000)
    assert r.gross == pytest.approx(90_000)
    expected = r.gross - r.federal_income_tax - r.state_income_tax - r.payroll_tax
    assert r.post_tax == pytest.approx(expected, abs=0.02)


def test_texas_has_no_state_income_tax() -> None:
    assert compute("family", "TX", 90_000).state_income_tax == 0


def test_retiree_pays_no_payroll_tax_and_keeps_social_security() -> None:
    r = compute("retiree", "IL", 60_000)
    assert r.payroll_tax == 0
    assert r.gross == pytest.approx(60_000)
    assert SOCIAL_SECURITY_2025 == pytest.approx(23_704.08)


def test_post_tax_rises_with_gross() -> None:
    values = [compute("family", "CA", g).post_tax for g in (70_000, 80_000, 90_000, 100_000)]
    assert values == sorted(values)


def test_solver_reaches_target_within_two_dollars() -> None:
    r = solve("retiree", "TX")
    assert TARGET <= r.post_tax <= TARGET + 2
    below = compute("retiree", "TX", r.gross - 3)
    assert below.post_tax < TARGET


def test_unknown_household_is_rejected() -> None:
    with pytest.raises(ValueError):
        compute("dog", "IL", 1)
