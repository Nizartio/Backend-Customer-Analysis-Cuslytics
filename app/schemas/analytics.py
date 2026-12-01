from typing import List, Optional, Dict
from pydantic import BaseModel

class MetricItem(BaseModel):
    value: Optional[float] = None
    definition: str

class TrendPoint(BaseModel):
    period: str
    label: str
    salesValue: float
    uniqueInvoices: Optional[int] = None
    unitsSold: Optional[int] = None

class TopProduct(BaseModel):
    productId: str
    description: str
    salesValue: float
    unitsSold: float
    uniqueInvoices: Optional[int] = None

class CountryShare(BaseModel):
    country: str
    transactionValue: float
    uniqueInvoices: Optional[int] = None

class CustomerSummary(BaseModel):
    identifiedCustomers: Optional[int] = None
    rfmStatus: str = "available"  # 'available' | 'unavailable' | 'pending'
    rfmMessage: Optional[str] = None

class DashboardMetrics(BaseModel):
    salesValue: MetricItem
    uniqueInvoices: MetricItem
    unitsSold: MetricItem
    identifiedCustomers: MetricItem

class DashboardFilters(BaseModel):
    startDate: str
    endDate: str
    country: str

class DashboardSnapshot(BaseModel):
    metrics: DashboardMetrics
    trend: List[TrendPoint]
    products: List[TopProduct]
    countries: Optional[List[CountryShare]] = None
    customerSummary: CustomerSummary
    status: Dict[str, Optional[str]]
    filters: DashboardFilters
    interval: str
    currencyCode: str = "GBP"
    countryOptions: List[str]
    source: Optional[str] = "api"
