from typing import Optional, Dict
from pydantic import BaseModel

class ReportExportRequest(BaseModel):
    reportType: str  # 'sales-summary' | 'product-performance' | 'customer-rfm' | 'kmeans-segmentation' | 'model-evaluation'
    format: str = "csv"  # 'csv' | 'xlsx'
    filters: Optional[Dict[str, str]] = None
    experimentId: Optional[str] = None
