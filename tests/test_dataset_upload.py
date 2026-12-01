import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.v1.dataset import router
from app.config import settings
from app.services.data_loader import DatasetManager


class DatasetUploadTests(unittest.TestCase):
    def setUp(self):
        app = FastAPI()
        app.include_router(router, prefix="/api/v1")
        self.client = TestClient(app)
        self.temp_dir = tempfile.TemporaryDirectory()
        self.reference_path = Path(self.temp_dir.name) / "Year 2009-2010.csv"
        self.reference_path.write_bytes(b"Invoice,Quantity\nA-1,2\n")
        self.patches = [
            patch.object(settings, "DATA_PATH", self.reference_path),
            patch.object(DatasetManager, "is_ready", return_value=True),
            patch.object(DatasetManager, "_clean_df", pd.DataFrame({"Invoice": ["A-1"]})),
            patch.object(DatasetManager, "_rfm_df", pd.DataFrame({"CustomerID": ["1"]})),
            patch.object(DatasetManager, "_date_range", {"start": "2026-01-01", "end": "2026-01-01"}),
            patch.object(DatasetManager, "_observation_date", None),
        ]
        for mocked in self.patches:
            mocked.start()
            self.addCleanup(mocked.stop)
        self.addCleanup(self.temp_dir.cleanup)

    def test_upload_verifies_file_contents_and_reuses_loaded_reference_data(self):
        response = self.client.post(
            "/api/v1/dataset/upload",
            files={"file": ("Year 2009-2010.csv", self.reference_path.read_bytes(), "text/csv")},
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["contentVerified"])
        self.assertTrue(response.json()["reusedExisting"])
        self.assertEqual(response.json()["cleanTransactionsCount"], 1)

    def test_upload_rejects_same_name_and_size_with_different_contents(self):
        response = self.client.post(
            "/api/v1/dataset/upload",
            files={"file": ("Year 2009-2010.csv", b"Invoice,Quantity\nB-1,2\n", "text/csv")},
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("Isi unggahan", response.json()["detail"])

    def test_upload_rejects_files_with_unsupported_names(self):
        response = self.client.post(
            "/api/v1/dataset/upload",
            files={"file": ("another.csv", b"data", "text/csv")},
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("tidak sama", response.json()["detail"])

    def test_upload_rejects_content_larger_than_the_supported_reference(self):
        response = self.client.post(
            "/api/v1/dataset/upload",
            files={
                "file": (
                    "Year 2009-2010.csv",
                    self.reference_path.read_bytes() + b"x",
                    "text/csv",
                )
            },
        )

        self.assertEqual(response.status_code, 413)

    def test_status_reports_configured_dataset_filename(self):
        response = self.client.get("/api/v1/dataset/status")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["filename"], self.reference_path.name)


if __name__ == "__main__":
    unittest.main()
