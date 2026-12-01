import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from app.config import settings
from app.services.data_loader import DatasetManager


class DatasetLoaderTests(unittest.TestCase):
    def test_loads_all_dataset_roles_from_bom_csv_files(self):
        source = pd.DataFrame(
            [
                ["A-1", "P1", "Product 1", 2, "2010-01-01 10:00:00", 5.0, 123, "UK", "Year 2009-2010"],
                ["A-2", "P1", "Product 1", 3, "2011-01-03 10:00:00", 5.0, 123, "UK", "Year 2010-2011"],
                ["C-3", "P1", "Product 1", -1, "2011-01-04 10:00:00", 5.0, 123, "UK", "Year 2010-2011"],
            ],
            columns=[
                "Invoice",
                "StockCode",
                "Description",
                "Quantity",
                "InvoiceDate",
                "Price",
                "Customer ID",
                "Country",
                "SourceSheet",
            ],
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            master_path = Path(temp_dir) / "cleaned_transactions.csv"
            sales_path = Path(temp_dir) / "sales_transactions.csv"
            customer_transactions_path = Path(temp_dir) / "customer_rfm_transactions.csv"
            rfm_path = Path(temp_dir) / "customer_rfm.csv"
            source.to_csv(master_path, index=False, encoding="utf-8-sig")

            sales = source.iloc[:2].copy()
            sales["Revenue"] = sales["Quantity"] * sales["Price"]
            sales.to_csv(sales_path, index=False, encoding="utf-8-sig")
            sales.to_csv(customer_transactions_path, index=False, encoding="utf-8-sig")
            pd.DataFrame(
                [
                    {
                        "Customer ID": "123",
                        "Recency": 1,
                        "Frequency": 2,
                        "Monetary": 25.0,
                        "LastPurchaseDate": "2011-01-03 10:00:00",
                        "SnapshotDate": "2011-01-04",
                    }
                ]
            ).to_csv(rfm_path, index=False, encoding="utf-8-sig")

            with patch.multiple(
                settings,
                DATA_PATH=master_path,
                SALES_DATA_PATH=sales_path,
                CUSTOMER_RFM_TRANSACTIONS_PATH=customer_transactions_path,
                CUSTOMER_RFM_PATH=rfm_path,
            ), patch.multiple(
                DatasetManager,
                _raw_df=None,
                _clean_df=None,
                _customer_clean_df=None,
                _rfm_df=None,
                _quality_snapshot=None,
                _observation_date=None,
                _date_range={},
                _loaded_at=None,
            ):
                DatasetManager.load_dataset()

                self.assertEqual(DatasetManager.get_raw_data().columns[0], "Invoice")
                self.assertEqual(len(DatasetManager.get_clean_data()), 2)
                self.assertEqual(len(DatasetManager.get_customer_clean_data()), 2)
                self.assertEqual(
                    DatasetManager.get_date_range(),
                    {"start": "2010-01-01", "end": "2011-01-03"},
                )
                self.assertEqual(DatasetManager.get_rfm_data().iloc[0]["Frequency"], 2)
                self.assertEqual(DatasetManager.get_observation_date_str(), "2011-01-04")


if __name__ == "__main__":
    unittest.main()
