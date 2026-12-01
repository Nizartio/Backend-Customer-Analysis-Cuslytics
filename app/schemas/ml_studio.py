from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel, Field

class MLStudioFeature(BaseModel):
    status: str = "available"
    sampleCount: Optional[int] = None
    minimum: Optional[float] = None
    maximum: Optional[float] = None
    mean: Optional[float] = None
    standardDeviation: Optional[float] = None

class MLStudioRfmMini(BaseModel):
    status: str = "available"
    message: Optional[str] = None
    features: Dict[str, MLStudioFeature]

class MLStudioPreprocessing(BaseModel):
    status: str = "available"
    name: Optional[str] = "Log1p + StandardScaler"
    version: Optional[str] = "1.0.0"

class MLStudioExperiment(BaseModel):
    id: str
    timestamp: str
    k: int
    randomSeed: int
    preprocessingVersion: Optional[str] = "1.0.0"
    status: str = "succeeded"  # 'queued' | 'running' | 'succeeded' | 'failed' | 'blocked'
    primaryMetric: Optional[Dict[str, Any]] = None
    message: Optional[str] = None
    startedAt: Optional[str] = None
    completedAt: Optional[str] = None
    evaluationAvailable: Optional[bool] = True

class MLStudioWorkspace(BaseModel):
    rfm: MLStudioRfmMini
    preprocessing: MLStudioPreprocessing
    history: List[MLStudioExperiment]

class TrainRequest(BaseModel):
    k: int = Field(ge=2, le=8, default=4, description="Number of clusters K (between 2 and 8)")
    randomSeed: int = Field(default=42, description="Random seed for reproducibility")

class ClusterProfile(BaseModel):
    clusterId: int
    name: str
    customerCount: int
    percentage: float
    recencyMean: float
    frequencyMean: float
    monetaryMean: float

class ActionItem(BaseModel):
    clusterId: int
    category: str
    title: str
    finding: str
    suggestedAction: str
    limitations: str

class TrainResponse(BaseModel):
    experimentId: str
    k: int
    inertia: float
    silhouetteScore: Optional[float]
    clusters: List[ClusterProfile]
    recommendations: List[ActionItem]
