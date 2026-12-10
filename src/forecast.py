"""Budget variance analysis and a simple trailing-average cash-flow forecast."""
from __future__ import annotations

import csv
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "monthly_financials.csv"
OUTPUTS = ROOT / "outputs"


def load_rows(path: Path = DATA) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    required = {
        "month", "revenue_budget", "revenue_actual",
        "operating_expense_budget", "operating_expense_actual",
        "capex_budget", "capex_actual",
    }
    if not rows or not required.issubset(rows[0]):
        raise ValueError("Input CSV is empty or missing required columns.")
    return rows


def number(row: dict, key: str) -> float:
    value = float(row[key])
    if value < 0:
        raise ValueError(f"{key} cannot be negative.")
    return value


def variance(actual: float, budget: float) -> tuple[float, float]:
    """Return dollar variance and percent variance; percent is None for zero budget."""
    dollars = actual - budget
    percent = (dollars / budget * 100) if budget else None
    return round(dollars, 2), round(percent, 2) if percent is not None else None


def analyze(rows: list[dict]) -> list[dict]:
    results = []
    for row in rows:
        result = {"month": row["month"]}
        for category in ("revenue", "operating_expense", "capex"):
            budget = number(row, f"{category}_budget")
            actual = number(row, f"{category}_actual")
            dollars, pct = variance(actual, budget)
            result[f"{category}_variance"] = dollars
            result[f"{category}_variance_pct"] = pct
        actual_net = (
            number(row, "revenue_actual")
            - number(row, "operating_expense_actual")
            - number(row, "capex_actual")
        )
        budget_net = (
            number(row, "revenue_budget")
            - number(row, "operating_expense_budget")
            - number(row, "capex_budget")
        )
        result["actual_net_cash_flow"] = round(actual_net, 2)
        result["budget_net_cash_flow"] = round(budget_net, 2)
        results.append(result)
    return results


def forecast(rows: list[dict], periods: int = 3, window: int = 3) -> list[dict]:
    if periods < 1 or window < 1 or len(rows) < window:
        raise ValueError("Need positive periods/window and enough historical rows.")
    history = rows[-window:]
    avg_revenue = mean(number(r, "revenue_actual") for r in history)
    avg_expense = mean(number(r, "operating_expense_actual") for r in history)
    avg_capex = mean(number(r, "capex_actual") for r in history)
    last_month = rows[-1]["month"]
    year, month = map(int, last_month.split("-"))
    output = []
    for _ in range(periods):
        month += 1
        if month == 13:
            year, month = year + 1, 1
        revenue, expense, capex = map(lambda x: round(x, 2), (avg_revenue, avg_expense, avg_capex))
        output.append({
            "month": f"{year:04d}-{month:02d}",
            "forecast_revenue": revenue,
            "forecast_operating_expense": expense,
            "forecast_capex": capex,
            "forecast_net_cash_flow": round(revenue - expense - capex, 2),
            "method": f"{window}-month trailing average",
        })
    return output


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    rows = load_rows()
    analysis = analyze(rows)
    projections = forecast(rows)
    write_csv(OUTPUTS / "budget_variance_analysis.csv", analysis)
    write_csv(OUTPUTS / "cash_flow_forecast.csv", projections)
    print(f"Analyzed {len(rows)} synthetic monthly records.")
    print(f"Created {len(projections)} forecast periods in {OUTPUTS}.")


if __name__ == "__main__":
    main()
