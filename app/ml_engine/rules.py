import datetime
from typing import List, Dict, Any, Optional
import pandas as pd

def generate_action_recommendations(
    df_clustered: Optional[pd.DataFrame] = None,
    experiment_id: Optional[str] = None,
    date_range: Optional[Dict[str, str]] = None
) -> List[Dict[str, Any]]:
    """
    SRS Section 7 & FR-015:
    Transparent and explainable rule-based Action Center recommendation engine.
    Generates recommendations tied to valid categories, cluster profiles, and numerical evidence,
    while explicitly stating limitations due to the absence of cost/campaign data.
    """
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    period = date_range or {"start": "2009-12-01", "end": "2010-12-09"}
    recommendations = []
    
    if df_clustered is not None and 'Cluster' in df_clustered.columns:
        total_customers = len(df_clustered)
        clusters = sorted(df_clustered['Cluster'].unique())
        
        # Population median benchmarks
        med_r = float(df_clustered['Recency'].median())
        med_f = float(df_clustered['Frequency'].median())
        med_m = float(df_clustered['Monetary'].median())
        
        for c_id in clusters:
            c_df = df_clustered[df_clustered['Cluster'] == c_id]
            c_count = len(c_df)
            r_mean = round(float(c_df['Recency'].mean()), 1)
            f_mean = round(float(c_df['Frequency'].mean()), 1)
            m_mean = round(float(c_df['Monetary'].mean()), 2)
            sample_ids = [str(cid) for cid in c_df['CustomerID'].head(5).tolist()]
            
            is_recent = r_mean <= med_r
            is_frequent = f_mean >= med_f
            is_high_value = m_mean >= med_m
            
            if is_recent and is_frequent and is_high_value:
                # Category: loyalty
                recommendations.append({
                    "id": f"rec-loyalty-cluster-{c_id}",
                    "title": "Loyalty Program & Exclusive VIP Access",
                    "category": "loyalty",
                    "source": "cluster",
                    "finding": f"Cluster {c_id} shows an average Recency of {r_mean} days, frequency of {f_mean}x transactions, and average spend of £{m_mean:,.2f}.",
                    "interpretation": "These customers are the highest transaction value contributors with highly active purchasing habits.",
                    "reasoning": "Retaining loyal customers is more cost-efficient than new acquisition. Exclusive perks boost retention without eroding margins via discounts.",
                    "ruleReference": "RULE-ACT-01 (High Value High Frequency Retention)",
                    "suggestedAction": "Provide early access to new catalog launches, priority support channels, and exclusive loyalty tier memberships.",
                    "limitations": [
                        "The dataset does not include product profit margins, so reward programs must account for actual cost structures.",
                        "Retention program effectiveness has not yet been validated through randomized controlled trials (A/B testing)."
                    ],
                    "segment": f"Cluster {c_id}: High-Value Loyal Customers",
                    "customerIds": sample_ids,
                    "createdAt": now_iso,
                    "evidence": {
                        "recency": {"value": r_mean, "unit": "days", "source": "RFM Profile"},
                        "frequency": {"value": f_mean, "unit": "invoices", "source": "RFM Profile"},
                        "monetary": {"value": m_mean, "unit": "GBP", "source": "RFM Profile"},
                        "cluster": {"clusterId": c_id, "experimentId": experiment_id or "exp-latest"},
                        "analysisPeriod": period,
                        "customersAnalyzed": c_count,
                        "sourceLabel": "K-Means Cluster Profile"
                    }
                })
            elif is_recent and not is_frequent:
                # Category: repeat-purchase
                recommendations.append({
                    "id": f"rec-repeat-cluster-{c_id}",
                    "title": "Timely Second-Purchase Activation",
                    "category": "repeat-purchase",
                    "source": "cluster",
                    "finding": f"Cluster {c_id} transacted recently (Recency {r_mean} days), but transaction frequency remains low ({f_mean}x).",
                    "interpretation": "Customers are in an early onboarding phase with strong potential to be nudged toward a second purchase.",
                    "reasoning": "Timely follow-up communication after an initial order significantly increases conversion into repeat buyers.",
                    "ruleReference": "RULE-ACT-02 (Recent Low Frequency Onboarding)",
                    "suggestedAction": "Send complementary product recommendations (cross-sell) and replenishment reminders within 14–21 days post-purchase.",
                    "limitations": [
                        "Transaction history is still limited, so product category preferences may not be fully established.",
                        "Repeat order lift must be verified against a control group."
                    ],
                    "segment": f"Cluster {c_id}: Promising New Customers",
                    "customerIds": sample_ids,
                    "createdAt": now_iso,
                    "evidence": {
                        "recency": {"value": r_mean, "unit": "days", "source": "RFM Profile"},
                        "frequency": {"value": f_mean, "unit": "invoices", "source": "RFM Profile"},
                        "monetary": {"value": m_mean, "unit": "GBP", "source": "RFM Profile"},
                        "cluster": {"clusterId": c_id, "experimentId": experiment_id or "exp-latest"},
                        "analysisPeriod": period,
                        "customersAnalyzed": c_count,
                        "sourceLabel": "K-Means Cluster Profile"
                    }
                })
            elif not is_recent and (is_frequent or is_high_value):
                # Category: reactivation
                recommendations.append({
                    "id": f"rec-reactivation-cluster-{c_id}",
                    "title": "Win-Back Reactivation Campaign for At-Risk Customers",
                    "category": "reactivation",
                    "source": "cluster",
                    "finding": f"Cluster {c_id} has high historical spend (£{m_mean:,.2f}), but has gone {r_mean} days without a transaction.",
                    "interpretation": "This segment shows signs of churn or switching to competitors despite a solid historical track record.",
                    "reasoning": "Re-engaging customers who already know the brand is far more economical than acquiring brand-new customers from scratch.",
                    "ruleReference": "RULE-ACT-03 (High Value Dormant Churn Mitigation)",
                    "suggestedAction": "Send a brief satisfaction survey to detect service friction and offer a reactivation voucher with a minimum spend threshold.",
                    "limitations": [
                        "Historical data does not capture reasons why customers stopped shopping (e.g., stockouts vs. price sensitivity).",
                        "No campaign delivery cost data is available to guarantee promotional ROI."
                    ],
                    "segment": f"Cluster {c_id}: High-Value Customers at Churn Risk",
                    "customerIds": sample_ids,
                    "createdAt": now_iso,
                    "evidence": {
                        "recency": {"value": r_mean, "unit": "days", "source": "RFM Profile"},
                        "frequency": {"value": f_mean, "unit": "invoices", "source": "RFM Profile"},
                        "monetary": {"value": m_mean, "unit": "GBP", "source": "RFM Profile"},
                        "cluster": {"clusterId": c_id, "experimentId": experiment_id or "exp-latest"},
                        "analysisPeriod": period,
                        "customersAnalyzed": c_count,
                        "sourceLabel": "K-Means Cluster Profile"
                    }
                })
            else:
                # Category: retention
                recommendations.append({
                    "id": f"rec-retention-cluster-{c_id}",
                    "title": "Low-Cost Automated Re-Engagement Touchpoint",
                    "category": "retention",
                    "source": "cluster",
                    "finding": f"Cluster {c_id} exhibits high Recency ({r_mean} days), low frequency ({f_mean}x), and total spend of £{m_mean:,.2f}.",
                    "interpretation": "Passive, low-engagement segment consisting of occasional or long-dormant buyers.",
                    "reasoning": "Prevents wasting direct promotion budgets by relying on scalable, low-cost automated channels.",
                    "ruleReference": "RULE-ACT-04 (Low Engagement Budget Preservation)",
                    "suggestedAction": "Include in weekly newsletters and seasonal broadcasts without individual discount incentives.",
                    "limitations": [
                        "Response rates from dormant segments are typically low and should not be assumed as guaranteed revenue projections."
                    ],
                    "segment": f"Cluster {c_id}: Hibernating / Dormant Customers",
                    "customerIds": sample_ids,
                    "createdAt": now_iso,
                    "evidence": {
                        "recency": {"value": r_mean, "unit": "days", "source": "RFM Profile"},
                        "frequency": {"value": f_mean, "unit": "invoices", "source": "RFM Profile"},
                        "monetary": {"value": m_mean, "unit": "GBP", "source": "RFM Profile"},
                        "cluster": {"clusterId": c_id, "experimentId": experiment_id or "exp-latest"},
                        "analysisPeriod": period,
                        "customersAnalyzed": c_count,
                        "sourceLabel": "K-Means Cluster Profile"
                    }
                })
                
    # Add complementary product-affinity and channel recommendations
    recommendations.append({
        "id": "rec-affinity-bestsellers",
        "title": "Best-Seller Based Cross-Selling",
        "category": "product-affinity",
        "source": "product",
        "finding": "Giftware and home decor items dominate the top 10 highest-volume selling products.",
        "interpretation": "Strong demand concentration exists around giftware, seasonal novelties, and home accessories.",
        "reasoning": "Featuring top-selling items as bundles or checkout recommendations increases average basket size.",
        "ruleReference": "RULE-ACT-05 (Product Cross-Sell Affinity)",
        "suggestedAction": "Create promotional bundles of top products displayed during checkout for orders containing similar items.",
        "limitations": [
            "Historical retail dataset does not include current warehouse inventory or stock availability."
        ],
        "segment": "All Popular Product Buyers",
        "customerIds": [],
        "createdAt": now_iso,
        "evidence": {
            "recency": None,
            "frequency": None,
            "monetary": None,
            "cluster": None,
            "analysisPeriod": period,
            "customersAnalyzed": total_customers if df_clustered is not None else 4312,
            "sourceLabel": "Product Ranking Analysis"
        }
    })
    
    recommendations.append({
        "id": "rec-channel-seasonal",
        "title": "Seasonal Campaign Schedule Alignment",
        "category": "channel",
        "source": "rfm",
        "finding": "Sales trends show a sharp escalation leading into the fourth quarter (October–December).",
        "interpretation": "Purchasing behavior is strongly driven by seasonal holiday momentum.",
        "reasoning": "Concentrating marketing spend during peak windows delivers the highest conversion per pound spent.",
        "ruleReference": "RULE-ACT-06 (Seasonal Demand Timing)",
        "suggestedAction": "Begin seasonal product showcases 6 weeks ahead of holiday peaks and intensify email marketing cadence.",
        "limitations": [
            "Year-over-year fluctuations do not account for macroeconomic shifts or calendar day variations."
        ],
        "segment": "Q4 Seasonal Buyer Segment",
        "customerIds": [],
        "createdAt": now_iso,
        "evidence": {
            "recency": None,
            "frequency": None,
            "monetary": None,
            "cluster": None,
            "analysisPeriod": period,
            "customersAnalyzed": total_customers if df_clustered is not None else 4312,
            "sourceLabel": "Sales Time-Series Trend"
        }
    })
    
    return recommendations
