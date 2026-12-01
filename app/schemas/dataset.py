from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class QualityDatasetMetadata(BaseModel):
    readStatus: str  # 'available' | 'pending' | 'failed'
    validationStatus: str  # 'passed' | 'warning' | 'failed' | 'pending'
    fileIdentity: Optional[str] = None
    rowCount: Optional[int] = None
    columnCount: Optional[int] = None
    transactionDateRange: Optional[Dict[str, str]] = None
    lastCheckedAt: Optional[str] = None
    errorMessage: Optional[str] = None

class QualityColumn(BaseModel):
    sourceName: Optional[str] = None
    conceptualName: Optional[str] = None
    detectedType: Optional[str] = None
    role: str
    validationStatus: str
    note: Optional[str] = None
    details: Optional[str] = None

class QualityIndicatorResult(BaseModel):
    count: Optional[int] = None
    details: Optional[str] = None

class QualityFindingCategory(BaseModel):
    category: str  # 'missing' | 'duplicate' | 'anomaly' | 'identity'
    count: int
    label: str
    detail: Optional[str] = None

class CleaningRule(BaseModel):
    id: str
    topic: str
    description: str
    impact: str
    affectedRows: Optional[int] = None
    status: str  # 'pending' | 'planned' | 'configured' | 'executed'

class CleaningAudit(BaseModel):
    rowCounts: Dict[str, Optional[int]]
    exclusionReasons: List[Dict[str, Any]]
    rules: List[CleaningRule]

class WarningItem(BaseModel):
    title: str
    impact: str
    action: str
    affectedRows: Optional[int] = None

class DataQualitySnapshot(BaseModel):
    dataset: QualityDatasetMetadata
    columns: List[QualityColumn]
    indicators: Dict[str, QualityIndicatorResult]
    findingCategories: List[QualityFindingCategory]
    cleaningAudit: CleaningAudit
    warnings: List[WarningItem]
    source: Optional[str] = "api"
