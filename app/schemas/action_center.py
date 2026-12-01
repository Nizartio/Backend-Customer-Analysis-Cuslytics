from typing import List, Optional, Dict, Union
from pydantic import BaseModel

class ActionCenterEvidenceMetric(BaseModel):
    value: Optional[float] = None
    unit: Optional[str] = None
    source: Optional[str] = None

class ActionCenterClusterEvidence(BaseModel):
    clusterId: Union[str, int]
    experimentId: Optional[str] = None

class ActionCenterEvidence(BaseModel):
    recency: Optional[ActionCenterEvidenceMetric] = None
    frequency: Optional[ActionCenterEvidenceMetric] = None
    monetary: Optional[ActionCenterEvidenceMetric] = None
    cluster: Optional[ActionCenterClusterEvidence] = None
    analysisPeriod: Optional[Dict[str, str]] = None
    customersAnalyzed: Optional[int] = None
    sourceLabel: Optional[str] = None

class ActionRecommendation(BaseModel):
    id: str
    title: str
    category: str  # 'repeat-purchase' | 'loyalty' | 'retention' | 'reactivation' | 'product-affinity' | 'channel'
    source: str    # 'rfm' | 'cluster' | 'product'
    finding: str
    interpretation: Optional[str] = None
    reasoning: str
    ruleReference: Optional[str] = None
    suggestedAction: str
    limitations: Optional[List[str]] = None
    segment: Optional[str] = None
    customerIds: Optional[List[str]] = None
    createdAt: Optional[str] = None
    evidence: Optional[ActionCenterEvidence] = None

class ActionCenterSnapshot(BaseModel):
    dataStatus: Optional[str] = "available"  # 'available' | 'partial' | 'unavailable'
    analysisPeriod: Optional[Dict[str, str]] = None
    sourceLabel: Optional[str] = "UCI Online Retail II"
    recommendations: List[ActionRecommendation]
