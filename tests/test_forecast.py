import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.forecast import analyze, forecast, variance


class ForecastTests(unittest.TestCase):
    def test_variance(self):
        self.assertEqual(variance(120, 100), (20, 20.0))

    def test_zero_budget_percent_is_none(self):
        self.assertEqual(variance(10, 0), (10, None))

    def test_analysis_net_cash_flow(self):
        row = {
            "month": "2026-01",
            "revenue_budget": "100", "revenue_actual": "120",
            "operating_expense_budget": "50", "operating_expense_actual": "60",
            "capex_budget": "10", "capex_actual": "5",
        }
        result = analyze([row])[0]
        self.assertEqual(result["actual_net_cash_flow"], 55.0)

    def test_forecast_periods_roll_over_year(self):
        rows = [
            {"month": f"2026-{m:02d}", "revenue_actual": "100",
             "operating_expense_actual": "40", "capex_actual": "10"}
            for m in (10, 11, 12)
        ]
        result = forecast(rows, periods=2, window=3)
        self.assertEqual([r["month"] for r in result], ["2027-01", "2027-02"])
        self.assertEqual(result[0]["forecast_net_cash_flow"], 50.0)

    def test_negative_amount_rejected(self):
        with self.assertRaises(ValueError):
            analyze([{"month":"2026-01","revenue_budget":"-1","revenue_actual":"1",
                     "operating_expense_budget":"1","operating_expense_actual":"1",
                     "capex_budget":"1","capex_actual":"1"}])


if __name__ == "__main__":
    unittest.main()
