import io
import datetime
from typing import List, Dict, Any, Tuple
import pandas as pd
from jinja2 import Environment, FileSystemLoader
from xhtml2pdf import pisa
from pathlib import Path

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
jinja_env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))

def generate_csv_report(data: List[Dict[str, Any]]) -> bytes:
    """Convert a list of dicts into UTF-8 CSV bytes."""
    df = pd.DataFrame(data)
    output = io.StringIO()
    df.to_csv(output, index=False, encoding="utf-8")
    return output.getvalue().encode("utf-8")

def generate_excel_report(data: List[Dict[str, Any]], sheet_name: str = "Sheet1") -> bytes:
    """Convert a list of dicts into XLSX (Excel) bytes."""
    df = pd.DataFrame(data)
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet_name)
    output.seek(0)
    return output.getvalue()

def generate_pdf_report(
    title: str,
    report_type: str,
    columns: List[str],
    rows: List[List[Any]]
) -> bytes:
    """Render tabular data into a formatted PDF document using xhtml2pdf."""
    template = jinja_env.get_template("report_template.html")
    html_content = template.render(
        title=title,
        report_type=report_type,
        columns=columns,
        rows=rows,
        total_entries=len(rows),
        generated_at=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    
    pdf_buffer = io.BytesIO()
    pisa_status = pisa.CreatePDF(html_content, dest=pdf_buffer)
    if pisa_status.err:
        raise RuntimeError("Failed to render PDF from HTML template.")
    pdf_buffer.seek(0)
    return pdf_buffer.getvalue()
