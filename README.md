# Financial Forecasting & Cash Flow Analysis

A Python-based financial planning project that analyzes monthly budget-versus-actual performance and produces a simple, transparent cash-flow forecast from synthetic financial data.

## Features
- Loads monthly revenue, operating expense, and capital expenditure data from CSV.
- Calculates actual-versus-budget dollar and percentage variances.
- Projects future revenue, expenses, and net cash flow using a trailing-average method.
- Exports analysis and forecast results as CSV files.
- Includes unit tests for calculations and input handling.

## Run
```bash
python -m src.forecast
python -m unittest discover -s tests -v
```

Outputs are written to `outputs/`. The included dataset is synthetic and is for demonstration only. Forecasts are illustrative, not investment or business advice.

## Methodology
The baseline forecast uses the average of the most recent three months for each financial category. Net cash flow is revenue less operating expenses and capital expenditures. Variance is actual minus budget; positive expense variance means spending exceeded budget.

## Project structure
- `data/monthly_financials.csv` — sample monthly data
- `src/forecast.py` — analysis and forecast logic
- `tests/test_forecast.py` — automated tests
- `outputs/` — generated reports
