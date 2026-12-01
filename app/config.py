import os
from pathlib import Path
from pydantic import BaseModel

class Settings(BaseModel):
    PROJECT_NAME: str = "CusLytics API"
    PROJECT_VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    DATA_PATH: Path = BASE_DIR / "data" / "cleaned_transactions.csv"
    SALES_DATA_PATH: Path = BASE_DIR / "data" / "sales_transactions.csv"
    CUSTOMER_RFM_TRANSACTIONS_PATH: Path = BASE_DIR / "data" / "customer_rfm_transactions.csv"
    CUSTOMER_RFM_PATH: Path = BASE_DIR / "data" / "customer_rfm.csv"
    STORAGE_DIR: Path = BASE_DIR / "storage"
    EXPERIMENTS_FILE: Path = STORAGE_DIR / "experiments.json"
    
    CURRENCY_CODE: str = "GBP"
    DEFAULT_RANDOM_SEED: int = 42
    MIN_K: int = 2
    MAX_K: int = 8
    
    # Optional Admin API Key for protected endpoints (SRS FR-018 / NFR-05)
    ADMIN_API_KEY: str = os.getenv("ADMIN_API_KEY", "cuslytics-admin-secret-key-2026")

settings = Settings()
os.makedirs(settings.STORAGE_DIR, exist_ok=True)
