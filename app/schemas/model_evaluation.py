from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel

class EvaluationClusterProfile(BaseModel):
    statistic: str = "mean"  # 'mean' | 'median'
    recency: Optional[float] = None
    frequency: Optional[float] = None
    monetary: Optional[float] = None

class EvaluationCluster(BaseModel):
    clusterId: Union[str, int]
    customerCount: int
    percentage: Optional[float] = None
    profile: Optional[EvaluationClusterProfile] = None

class EvaluationPoint(BaseModel):
    customerId: str
    clusterId: Union[str, int]
    recency: Optional[float] = None
    frequency: Optional[float] = None
    monetary: Optional[float] = None

class SilhouetteMetric(BaseModel):
    status: str = "valid"  # 'valid' | 'invalid' | 'unavailable'
    value: Optional[float] = None
    reason: Optional[str] = None

class EvaluationMetrics(BaseModel):
    inertia: Optional[float] = None
    silhouette: Optional[SilhouetteMetric] = None

class ModelEvaluationSnapshot(BaseModel):
    experiment: Dict[str, Any]
    metrics: EvaluationMetrics
    clusters: List[EvaluationCluster]
    points: Optional[List[EvaluationPoint]] = None
    monetaryUnit: Optional[str] = "GBP"
