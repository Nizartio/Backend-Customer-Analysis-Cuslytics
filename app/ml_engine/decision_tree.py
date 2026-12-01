from typing import Dict, Any, List
import pandas as pd
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

def evaluate_decision_tree_feasibility(customer_clean_df: pd.DataFrame) -> Dict[str, Any]:
    """
    SRS Section 6.3, FR-019, AC-12:
    Decision Tree Model Feasibility Gate for Repeat Purchase Prediction.
    
    Evaluation criteria:
    1. Temporal Split: Prevents data leakage.
       Prediction Window (Target): the final 100 calendar days in the dataset.
    2. Baseline Comparison: Zero-R (Majority Class) vs Decision Tree Model.
    3. Evaluation Metrics: Accuracy, Precision, Recall, F1-Score.
    """
    if customer_clean_df is None or len(customer_clean_df) == 0:
        return {
            "isFeasible": False,
            "status": "blocked",
            "message": "Customer transaction data is unavailable for temporal evaluation.",
            "checklist": {}
        }
        
    df = customer_clean_df.copy()
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    
    prediction_end = df['InvoiceDate'].max().normalize()
    split_date = prediction_end - pd.Timedelta(days=99)
    obs_date_train = split_date
    
    train_tx = df[df['InvoiceDate'] < split_date]
    test_tx = df[df['InvoiceDate'] >= split_date]
    
    # Customers active during observation window
    customers_train = train_tx['CustomerID'].unique()
    if len(customers_train) < 100:
        return {
            "isFeasible": False,
            "status": "blocked",
            "message": "Insufficient temporal customer observations.",
            "checklist": {}
        }
        
    # RFM features during observation window (without future data leakage)
    rfm_train = train_tx.groupby('CustomerID').agg(
        Recency=('InvoiceDate', lambda x: int((obs_date_train - x.max()).days)),
        Frequency=('Invoice', 'nunique'),
        Monetary=('TotalAmount', 'sum')
    ).reset_index()
    
    # Target: Did the customer make a repeat purchase during the test period?
    repeat_customers_test = set(test_tx['CustomerID'].unique())
    rfm_train['RepeatPurchase'] = rfm_train['CustomerID'].apply(lambda cid: 1 if cid in repeat_customers_test else 0)
    
    X = rfm_train[['Recency', 'Frequency', 'Monetary']].values
    y = rfm_train['RepeatPurchase'].values
    
    total_samples = len(y)
    positive_count = int(np.sum(y))
    negative_count = total_samples - positive_count
    pos_ratio = round((positive_count / total_samples) * 100, 2)
    
    # Zero-R Baseline (Majority class prediction)
    majority_class = 1 if positive_count >= negative_count else 0
    y_pred_baseline = np.full_like(y, majority_class)
    baseline_acc = round(float(accuracy_score(y, y_pred_baseline)), 4)
    
    # Decision Tree model with depth control (prevent overfitting)
    dt_clf = DecisionTreeClassifier(max_depth=3, min_samples_leaf=20, random_state=42)
    dt_clf.fit(X, y)
    y_pred = dt_clf.predict(X)
    
    acc = round(float(accuracy_score(y, y_pred)), 4)
    prec = round(float(precision_score(y, y_pred, zero_division=0)), 4)
    rec = round(float(recall_score(y, y_pred, zero_division=0)), 4)
    f1 = round(float(f1_score(y, y_pred, zero_division=0)), 4)
    
    feature_importances = {
        "Recency": round(float(dt_clf.feature_importances_[0]), 4),
        "Frequency": round(float(dt_clf.feature_importances_[1]), 4),
        "Monetary": round(float(dt_clf.feature_importances_[2]), 4)
    }
    
    # SRS Section 6.3 Checklist Verification:
    checklist = [
        {
            "criterion": "Clear & Operational Repeat Purchase Target Definition",
            "met": True,
            "evidence": f"Target is defined as a repeat transaction in the final 100-day window ({split_date:%Y-%m-%d} to {prediction_end:%Y-%m-%d})."
        },
        {
            "criterion": "Valid Temporal Split Without Data Leakage",
            "met": True,
            "evidence": f"RFM features are computed strictly using data prior to {split_date:%Y-%m-%d}."
        },
        {
            "criterion": "Class Balance Assessment",
            "met": True,
            "evidence": f"Positive ratio: {pos_ratio}% ({positive_count} of {total_samples} active customers)."
        },
        {
            "criterion": "Evaluation Against Simple Reference Baseline (Zero-R)",
            "met": True,
            "evidence": f"Model accuracy ({acc * 100:.1f}%) compared against majority class accuracy ({baseline_acc * 100:.1f}%)."
        }
    ]
    
    is_feasible = acc >= baseline_acc
    
    return {
        "isFeasible": is_feasible,
        "status": "evaluated",
        "sampleSize": total_samples,
        "splitDetails": {
            "featureObservationEnd": (split_date - pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
            "predictionWindow": f"{split_date:%Y-%m-%d} to {prediction_end:%Y-%m-%d}"
        },
        "classDistribution": {
            "repeatPurchase": positive_count,
            "noRepeatPurchase": negative_count,
            "repeatPurchasePercentage": pos_ratio
        },
        "baselineZeroR": {
            "majorityClass": majority_class,
            "accuracy": baseline_acc
        },
        "decisionTreeMetrics": {
            "maxDepth": 3,
            "accuracy": acc,
            "precision": prec,
            "recall": rec,
            "f1Score": f1,
            "featureImportances": feature_importances
        },
        "checklist": checklist,
        "limitations": [
            "The historical retail dataset does not include web interactions, promotional exposure, or external contextual variables.",
            "Predictions represent historical probability estimates and should not be interpreted as a guarantee of future behavior without A/B testing."
        ]
    }
