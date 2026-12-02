import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1.status import router
from app.config import settings


class DataStatusTests(unittest.TestCase):
    def setUp(self):
        self.app = FastAPI()
        self.app.include_router(router, prefix="/api/v1")
        self.client = TestClient(self.app)
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.temp_dir.name)
        self.paths = {
            "DATA_PATH": self.data_dir / "cleaned_transactions.csv",
            "CUSTOMER_RFM_TRANSACTIONS_PATH": self.data_dir / "customer_rfm_transactions.csv",
            "CUSTOMER_RFM_PATH": self.data_dir / "customer_rfm.csv",
            "SALES_DATA_PATH": self.data_dir / "sales_transactions.csv",
        }
        self.settings_patch = patch.multiple(settings, **self.paths)
        self.settings_patch.start()
        self.addCleanup(self.settings_patch.stop)
        self.addCleanup(self.temp_dir.cleanup)

    def test_reports_all_required_files_available(self):
        for path in self.paths.values():
            path.write_text("data", encoding="utf-8")

        response = self.client.get("/api/v1/status")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ready")
        self.assertTrue(response.json()["ready"])
        self.assertTrue(all(file["available"] for file in response.json()["files"]))
        self.assertEqual(response.json()["missingFiles"], [])

    def test_reports_missing_files_and_where_to_put_them(self):
        self.paths["DATA_PATH"].write_text("data", encoding="utf-8")

        response = self.client.get("/api/v1/status")
        body = response.json()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(body["status"], "missing_data")
        self.assertFalse(body["ready"])
        self.assertEqual(
            body["missingFiles"],
            [
                "customer_rfm_transactions.csv",
                "customer_rfm.csv",
                "sales_transactions.csv",
            ],
        )
        self.assertIn("backend data/ directory", body["message"])


if __name__ == "__main__":
    unittest.main()
