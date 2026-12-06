"""Command line: after-tax-76060 [--states IL CA TX] [--households retiree family] [--csv FILE]."""

from __future__ import annotations

import argparse
import csv
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path

from after_tax_76060 import __version__
from after_tax_76060.model import HOUSEHOLDS, STATES, TARGET, YEAR, Result, solve

LABELS = {
    "retiree": "Retiree, 70, single, owns her home",
    "family": "Married couple, three children, one earner",
}


def table(results: list[Result]) -> str:
    head = (
        f"{'Household':<44}{'State':<7}{'Gross needed':>14}{'Federal':>11}"
        f"{'State tax':>11}{'Payroll':>10}{'Post-tax':>11}"
    )
    rows = [head, "-" * len(head)]
    for r in results:
        rows.append(
            f"{LABELS[r.household]:<44}{r.state:<7}{r.gross:>14,.0f}{r.federal_income_tax:>11,.0f}"
            f"{r.state_income_tax:>11,.0f}{r.payroll_tax:>10,.0f}{r.post_tax:>11,.0f}"
        )
    return "\n".join(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="after-tax-76060")
    parser.add_argument("--version", action="version", version=f"after-tax-76060 {__version__}")
    parser.add_argument("--states", nargs="+", default=list(STATES))
    parser.add_argument("--households", nargs="+", default=list(HOUSEHOLDS), choices=HOUSEHOLDS)
    parser.add_argument("--target", type=float, default=TARGET)
    parser.add_argument("--csv", type=Path, help="also write the results to this CSV file")
    args = parser.parse_args(argv)

    results = [solve(h, s, args.target) for h in args.households for s in args.states]
    print(
        f"Gross cash income needed to reach ${args.target:,.0f} after taxes and credits, "
        f"tax year {YEAR}"
    )
    print(table(results))
    print(
        f"Computed with policyengine-us {version('policyengine-us')}. "
        "Federal and state income tax are after refundable credits; payroll is the employee share."
    )
    if args.csv:
        with args.csv.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(asdict(results[0])))
            writer.writeheader()
            for r in results:
                writer.writerow(asdict(r))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
