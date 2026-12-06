"""Household situations, the post-tax measure and the solver, on top of PolicyEngine US."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from policyengine_us import Simulation

TARGET = 76_060.0
"""2025 median household income after taxes and credits, U.S. Census Bureau, P60-289."""

YEAR = 2025
STATES = ("IL", "CA", "TX")
HOUSEHOLDS = ("retiree", "family")

SOCIAL_SECURITY_2025 = round(1_975.34 * 12, 2)
"""Average monthly retired-worker benefit for December 2024 (payable through 2025), x 12.
Source: SSA, Annual Statistical Supplement 2025, Table 5.A1."""

FAMILY_CHILD_AGES = (4, 8, 12)
ADULT_AGE = 40
RETIREE_AGE = 70


@dataclass(frozen=True)
class Result:
    household: str
    state: str
    gross: float
    federal_income_tax: float
    state_income_tax: float
    payroll_tax: float
    post_tax: float


def situation(household: str, state: str, gross: float, year: int = YEAR) -> dict[str, Any]:
    """A PolicyEngine situation. Gross is all cash income before taxes."""
    y = str(year)
    if household == "retiree":
        pension = max(gross - SOCIAL_SECURITY_2025, 0.0)
        people: dict[str, Any] = {
            "retiree": {
                "age": {y: RETIREE_AGE},
                "social_security_retirement": {y: SOCIAL_SECURITY_2025},
                "taxable_pension_income": {y: pension},
            }
        }
        marital = {"m": {"members": ["retiree"]}}
    elif household == "family":
        people = {
            "earner": {"age": {y: ADULT_AGE}, "employment_income": {y: gross}},
            "spouse": {"age": {y: ADULT_AGE}},
        }
        marital = {"m": {"members": ["earner", "spouse"]}}
        for i, age in enumerate(FAMILY_CHILD_AGES, start=1):
            people[f"child{i}"] = {"age": {y: age}}
            marital[f"c{i}"] = {"members": [f"child{i}"]}
    else:
        raise ValueError(f"unknown household {household!r}")
    members = list(people)
    return {
        "people": people,
        "tax_units": {"t": {"members": members}},
        "families": {"f": {"members": members}},
        "spm_units": {"s": {"members": members}},
        "marital_units": marital,
        "households": {"h": {"members": members, "state_name": {y: state}}},
    }


def _total(sim: Any, variable: str, year: int) -> float:
    return float(sim.calculate(variable, year).sum())


def compute(household: str, state: str, gross: float, year: int = YEAR) -> Result:
    """Post-tax income: cash income minus federal and state income taxes (after refundable
    credits) and the employee share of payroll taxes. Noncash benefits are left out, as in
    the Census post-tax measure."""
    sim = Simulation(situation=situation(household, state, gross, year))
    cash = (
        _total(sim, "employment_income", year)
        + _total(sim, "taxable_pension_income", year)
        + _total(sim, "social_security", year)
    )
    federal = _total(sim, "income_tax", year)
    state_tax = _total(sim, "state_income_tax", year)
    payroll = _total(sim, "employee_social_security_tax", year) + _total(
        sim, "employee_medicare_tax", year
    )
    return Result(
        household=household,
        state=state,
        gross=round(cash, 2),
        federal_income_tax=round(federal, 2),
        state_income_tax=round(state_tax, 2),
        payroll_tax=round(payroll, 2),
        post_tax=round(cash - federal - state_tax - payroll, 2),
    )


def solve(
    household: str, state: str, target: float = TARGET, year: int = YEAR, tolerance: float = 1.0
) -> Result:
    """Smallest gross income (to the tolerance) whose post-tax income reaches the target."""
    low, high = 0.5 * target, 2.0 * target
    if compute(household, state, high, year).post_tax < target:
        raise ValueError("target not reached at twice the target; widen the bracket")
    while high - low > tolerance:
        mid = (low + high) / 2
        if compute(household, state, mid, year).post_tax >= target:
            high = mid
        else:
            low = mid
    return compute(household, state, round(high, 2), year)
