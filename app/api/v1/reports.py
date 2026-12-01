from typing import Optional
from fastapi import APIRouter, Response, HTTPException, Query, Depends
from app.services.data_loader import DatasetManager
from app.services.experiment_store import ExperimentStore
from app.core.exceptions import DatasetNotReadyException
from app.core.security import verify_admin_access
from app.schemas.reports import ReportExportRequest
from app.services.pdf_generator import generate_csv_report, generate_excel_report, generate_pdf_report
from app.ml_engine.segmentation import execute_kmeans_pipeline

router = APIRouter(prefix="/reports", tags=["Reports"])

def _build_report_payload(
    report_type: str,
    experiment_id: Optional[str] = None,
    filters: Optional[dict] = None
):
    """Prepare tabular data for CSV, Excel, or PDF export with applied filters."""
    if not DatasetManager.is_ready():
        raise DatasetNotReadyException()
        
    filters = filters or {}
    start_date = filters.get("startDate")
    end_date = filters.get("endDate")
    country = filters.get("country")
    ranking_metric = filters.get("rankingMetric", "salesValue")
        
    if report_type == "sales-summary":
        dash = DatasetManager.get_dashboard_data(
            start_date=start_date,
            end_date=end_date,
            country=country or "All Countries",
            interval="month"
        )
        trend = dash.get("trend", [])
        title = "Monthly Sales Summary"
        columns = ["Period", "Sales Value (£)", "Unique Invoices", "Units Sold"]
        rows = [
            [p["period"], f"£{p['salesValue']:,.2f}", p["uniqueInvoices"], p["unitsSold"]]
            for p in trend
        ]
        export_data = [
            {
                "Period": p["period"],
                "SalesValue_GBP": p["salesValue"],
                "UniqueInvoices": p["uniqueInvoices"],
                "UnitsSold": p["unitsSold"]
            }
            for p in trend
        ]
        
    elif report_type == "product-performance":
        dash = DatasetManager.get_dashboard_data(
            start_date=start_date,
            end_date=end_date,
            country=country or "All Countries"
        )
        products = list(dash.get("products", []))
        if ranking_metric == "unitsSold":
            products.sort(key=lambda x: x.get("unitsSold", 0), reverse=True)
        elif ranking_metric == "uniqueInvoices":
            products.sort(key=lambda x: x.get("uniqueInvoices", 0), reverse=True)
        else:
            products.sort(key=lambda x: x.get("salesValue", 0), reverse=True)

        title = "Top Product Performance Ranking"
        columns = ["StockCode", "Description", "Total Sales (£)", "Units Sold", "Unique Invoices"]
        rows = [
            [prod["productId"], prod["description"], f"£{prod['salesValue']:,.2f}", prod["unitsSold"], prod["uniqueInvoices"]]
            for prod in products
        ]
        export_data = [
            {
                "StockCode": prod["productId"],
                "Description": prod["description"],
                "SalesValue_GBP": prod["salesValue"],
                "UnitsSold": prod["unitsSold"],
                "UniqueInvoices": prod["uniqueInvoices"]
            }
            for prod in products
        ]
        
    elif report_type == "customer-rfm":
        rfm = DatasetManager.get_rfm_data()
        title = "Identified Customer RFM Profiles"
        columns = ["Customer ID", "Recency (Days)", "Frequency (Invoices)", "Monetary (£)"]
        rows = [
            [row["CustomerID"], row["Recency"], row["Frequency"], f"£{row['Monetary']:,.2f}"]
            for _, row in rfm.head(500).iterrows()  # First 500 rows for PDF
        ]
        export_data = rfm.to_dict(orient="records")
        
    elif report_type in ["kmeans-segmentation", "model-evaluation"]:
        exp_id = experiment_id or ExperimentStore.get_latest_experiment_id()
        if not exp_id:
            res = execute_kmeans_pipeline(
                DatasetManager.get_rfm_data(),
                k=4,
                random_seed=42,
                date_range=DatasetManager.get_date_range()
            )
            eval_data = res["evaluation"]
        else:
            eval_data = ExperimentStore.get_evaluation(exp_id)
            if not eval_data:
                res = execute_kmeans_pipeline(
                    DatasetManager.get_rfm_data(),
                    k=4,
                    random_seed=42,
                    date_range=DatasetManager.get_date_range()
                )
                eval_data = res["evaluation"]
                
        clusters = eval_data.get("clusters", [])
        title = f"K-Means Segmentation Evaluation ({eval_data['experiment'].get('id', 'N/A')})"
        columns = ["Cluster ID", "Customer Count", "Percentage (%)", "Mean Recency", "Mean Frequency", "Mean Monetary (£)"]
        rows = [
            [
                f"Cluster {c['clusterId']}",
                c["customerCount"],
                f"{c.get('percentage', 0)}%",
                c.get("profile", {}).get("recency", 0),
                c.get("profile", {}).get("frequency", 0),
                f"£{c.get('profile', {}).get('monetary', 0):,.2f}"
            ]
            for c in clusters
        ]
        export_data = [
            {
                "ClusterId": c["clusterId"],
                "CustomerCount": c["customerCount"],
                "Percentage": c.get("percentage"),
                "RecencyMean": c.get("profile", {}).get("recency"),
                "FrequencyMean": c.get("profile", {}).get("frequency"),
                "MonetaryMean": c.get("profile", {}).get("monetary")
            }
            for c in clusters
        ]
    else:
        raise HTTPException(status_code=400, detail=f"Report type '{report_type}' is not supported.")
        
    return title, columns, rows, export_data

@router.post("/export")
def export_report_post(payload: ReportExportRequest, _: bool = Depends(verify_admin_access)):
    """
    SRS FR-016: Export analytics and experiment results in CSV, XLSX, or PDF format.
    """
    title, columns, rows, export_data = _build_report_payload(payload.reportType, payload.experimentId, payload.filters)
    fmt = payload.format.lower()
    
    if fmt == "csv":
        content = generate_csv_report(export_data)
        media_type = "text/csv"
        filename = f"{payload.reportType}.csv"
    elif fmt in ["xlsx", "excel"]:
        content = generate_excel_report(export_data, sheet_name=payload.reportType[:30])
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        filename = f"{payload.reportType}.xlsx"
    elif fmt == "pdf":
        content = generate_pdf_report(title, payload.reportType, columns, rows)
        media_type = "application/pdf"
        filename = f"{payload.reportType}.pdf"
    else:
        raise HTTPException(status_code=400, detail=f"Format '{payload.format}' is not supported. Choose csv, xlsx, or pdf.")
        
    return Response(
        content=content,
        media_type=media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Access-Control-Expose-Headers": "Content-Disposition"
        }
    )

@router.get("/export")
def export_report_get(
    reportType: str = Query("sales-summary", description="Report type"),
    format: str = Query("csv", description="File format (csv/xlsx/pdf)"),
    experimentId: Optional[str] = Query(None, description="Experiment ID"),
    startDate: Optional[str] = Query(None, description="Filter start date"),
    endDate: Optional[str] = Query(None, description="Filter end date"),
    country: Optional[str] = Query(None, description="Filter country"),
    _: bool = Depends(verify_admin_access)
):
    """GET endpoint for direct browser file downloads."""
    filters = {}
    if startDate:
        filters["startDate"] = startDate
    if endDate:
        filters["endDate"] = endDate
    if country:
        filters["country"] = country
    req = ReportExportRequest(reportType=reportType, format=format, experimentId=experimentId, filters=filters)
    return export_report_post(req, _)
