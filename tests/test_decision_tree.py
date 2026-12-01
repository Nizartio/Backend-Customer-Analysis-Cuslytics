import unittest

import pandas as pd

from app.ml_engine.decision_tree import evaluate_decision_tree_feasibility


class DecisionTreeFeasibilityTests(unittest.TestCase):
    def test_uses_final_100_days_for_dataset_temporal_split(self):
        rows = []
        for customer_id in range(120):
            rows.append(
                {
                    "CustomerID": str(customer_id),
                    "Invoice": f"TRAIN-{customer_id}",
                    "InvoiceDate": pd.Timestamp("2025-01-01"),
                    "TotalAmount": 10.0,
                }
            )
            if customer_id < 50:
                rows.append(
                    {
                        "CustomerID": str(customer_id),
                        "Invoice": f"TEST-{customer_id}",
                        "InvoiceDate": pd.Timestamp("2025-12-10"),
                        "TotalAmount": 15.0,
                    }
                )
        rows.append(
            {
                "CustomerID": "119",
                "Invoice": "TEST-END",
                "InvoiceDate": pd.Timestamp("2026-03-10"),
                "TotalAmount": 20.0,
            }
        )

        result = evaluate_decision_tree_feasibility(pd.DataFrame(rows))

        self.assertEqual(result["status"], "evaluated")
        self.assertEqual(
            result["splitDetails"],
            {
                "featureObservationEnd": "2025-11-30",
                "predictionWindow": "2025-12-01 to 2026-03-10",
            },
        )


if __name__ == "__main__":
    unittest.main()
