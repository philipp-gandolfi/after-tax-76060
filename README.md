# after-tax-76060

[![tests](https://github.com/philipp-gandolfi/after-tax-76060/actions/workflows/tests.yml/badge.svg)](https://github.com/philipp-gandolfi/after-tax-76060/actions/workflows/tests.yml)

**The Census Bureau put the 2025 median household income after taxes and credits at $76,060. after-tax-76060 asks what gross income two different households need to reach that same amount in Illinois, California and Texas, and computes it with PolicyEngine US.**

Independent open-source project. Not affiliated with or endorsed by PolicyEngine or the U.S. Census Bureau.

Status: `alpha` · Apache 2.0 · Python 3.11–3.13 · PolicyEngine US · tax year 2025

## Try it in two minutes

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/philipp-gandolfi/after-tax-76060?quickstart=1)

**No install:** open a codespace, wait until the terminal is ready (about two minutes), then run `after-tax-76060 --csv results/2025.csv`. A codespace runs on the free monthly hours of your own GitHub account.

With pip:

```sh
git clone https://github.com/philipp-gandolfi/after-tax-76060
cd after-tax-76060
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
after-tax-76060 --csv results/2025.csv
```

## What you will see

```text
Gross cash income needed to reach $76,060 after taxes and credits, tax year 2025
Household                                   State    Gross needed    Federal  State tax   Payroll   Post-tax
------------------------------------------------------------------------------------------------------------
Retiree, 70, single, owns her home          IL             83,373      7,312          0         0     76,060
Retiree, 70, single, owns her home          CA             85,448      7,796      1,591         0     76,060
Retiree, 70, single, owns her home          TX             83,373      7,312          0         0     76,060
Married couple, three children, one earner  IL             85,541       -592      3,529     6,544     76,060
Married couple, three children, one earner  CA             81,149     -1,119          0     6,208     76,060
Married couple, three children, one earner  TX             81,149     -1,119          0     6,208     76,060
Computed with policyengine-us 2.171.2. Federal and state income tax are after refundable credits; payroll is the employee share.
```

## The problem

A median is one number for 130 million households. Two households with the same income after taxes can live very different lives, and two households in different states need different gross incomes to get there. The headline figure does not show either difference.

## What it does

For each household and state, the tool searches the gross cash income at which post-tax income reaches $76,060, to the nearest dollar, and shows the taxes that explain the gap.

- **Post-tax income** = cash income (wages, pension, Social Security) minus federal income tax and state income tax, both after refundable credits, minus the employee share of Social Security and Medicare tax. Noncash benefits are left out, as in the Census post-tax measure.
- **Retiree:** 70, single, owns her home. Social Security is set to the average retired-worker benefit for December 2024 ($1,975.34 a month, SSA Annual Statistical Supplement 2025, Table 5.A1), paid through 2025; the rest of her income is a taxable private pension.
- **Family:** married couple, both 40, children aged 4, 8 and 12, one earner with wages.
- **Target:** $76,060, U.S. Census Bureau, *Income in the United States: 2025* (P60-289, September 2026).

The run writes `results/2025.csv`. Every number in it comes from the model at the version printed under the table.

**The axes question.** The notebook [`notebooks/two_households_axes.ipynb`](notebooks/two_households_axes.ipynb) finds the same incomes a second way: one PolicyEngine simulation with an axis of 301 points over $70,000 to $100,000, and linear interpolation where post-tax income crosses $76,060. It prints both answers side by side. Whether axes plus interpolation is the intended way to solve for an input, or PolicyEngine offers a supported solver, is the open question. A test executes the notebook on every run.

## Run the checks

```sh
pip install -e ".[test]" ruff==0.16.9 mypy==2.4.1
ruff check . && ruff format --check .
mypy
pytest -q
```

## Status: alpha

These are two illustrative households, not typical ones; the household facts above are assumptions and are stated so you can change them. Rent is not entered, so renter credits (for example California's) are not counted. Local income taxes, health premiums and noncash benefits are outside the measure. The Census figure comes from a survey with modeled taxes; PolicyEngine's rules can differ from the Census tax model. Results change when PolicyEngine updates its rules: the version is printed with every run.

## How this was built

Requirements, decision rules and acceptance criteria by Philipp Gandolfi. Implemented with AI coding assistants (Claude, ChatGPT); the model that builds a change never reviews it. Acceptance is based on the tests in this repository.

The review fields this project reports (problem, change, what to check, cost, comparison, review date) follow [progress-test](https://github.com/philipp-gandolfi/progress-test).

## Releases and security

Every release carries the wheel, the source archive, an SBOM and signed build provenance. Verify a download with `gh attestation verify <file> --repo philipp-gandolfi/after-tax-76060`. Report a security problem privately, see [SECURITY.md](SECURITY.md).

## License

Apache 2.0, see [LICENSE](LICENSE).
