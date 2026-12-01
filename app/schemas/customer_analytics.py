from typing import List, Optional, Dict
from pydantic import BaseModel

class CustomerHistoryPoint(BaseModel):
    period: str
    label: str
    transactionValue: Optional[float] = None
    uniqueInvoices: Optional[int] = None

class CustomerRfmRecord(BaseModel):
    customerId: str
    recency: Optional[int] = None
    frequency: Optional[int] = None
    monetary: Optional[float] = None
    clusterLabel: Optional[str] = None
    profile: Optional[str] = None
    history: Optional[List[CustomerHistoryPoint]] = None

class CustomerDistributionBin(BaseModel):
    label: str
    count: int
    rangeStart: Optional[float] = None
    rangeEnd: Optional[float] = None

class CustomerAnalyticsSummary(BaseModel):
    eligibleCustomers: Optional[int] = None
    customersWithRfmProfiles: Optional[int] = None
    segmentationStatus: str = "available"  # 'available' | 'unavailable' | 'pending'
    observationDate: Optional[str] = None
    analysisPeriod: Optional[Dict[str, str]] = None
    segmentationMessage: Optional[str] = None

class CustomerAnalyticsSnapshot(BaseModel):
    summary: CustomerAnalyticsSummary
    distributions: Optional[Dict[str, List[CustomerDistributionBin]]] = None
    customers: List[CustomerRfmRecord]
    currencyCode: Optional[str] = "GBP"
    source: Optional[str] = "api"
