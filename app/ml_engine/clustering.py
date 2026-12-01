from typing import List, Dict, Any
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

def evaluate_elbow_curve(rfm_df: pd.DataFrame, min_k: int = 2, max_k: int = 8, random_seed: int = 42) -> List[Dict[str, Any]]:
    """
    Compute Elbow Curve evaluation (Inertia and Silhouette Score) for K = min_k .. max_k.
    Helps analysts select the optimal cluster count.
    """
    features = rfm_df[['Recency', 'Frequency', 'Monetary']].copy()
    features_log = np.log1p(features)
    
    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(features_log)
    
    results = []
    sample_size = min(2000, len(rfm_df))
    
    for k in range(min_k, max_k + 1):
        km = KMeans(n_clusters=k, random_state=random_seed, n_init=10)
        labels = km.fit_predict(scaled_data)
        inertia = float(km.inertia_)
        try:
            sil = float(silhouette_score(scaled_data, labels, sample_size=sample_size, random_state=random_seed))
        except Exception:
            sil = None
            
        results.append({
            "k": k,
            "inertia": round(inertia, 2),
            "silhouetteScore": round(sil, 3) if sil is not None else None
        })
        
    return results

def compute_rfm_quantile_baseline(rfm_df: pd.DataFrame) -> pd.DataFrame:
    """
    SRS Baseline: Quantile-based RFM segmentation (1-4) as a reference baseline against K-Means.
    """
    df = rfm_df.copy()
    # Recency: smaller value = better (quartile 4 = most recent)
    df['R_Score'] = pd.qcut(df['Recency'], q=4, labels=[4, 3, 2, 1])
    # Frequency & Monetary: larger value = better
    df['F_Score'] = pd.qcut(df['Frequency'].rank(method='first'), q=4, labels=[1, 2, 3, 4])
    df['M_Score'] = pd.qcut(df['Monetary'], q=4, labels=[1, 2, 3, 4])
    df['RFM_Segment'] = df['R_Score'].astype(str) + df['F_Score'].astype(str) + df['M_Score'].astype(str)
    return df
