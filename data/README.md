# Dataset files

The backend expects these local CSV files in this directory:

- `cleaned_transactions.csv` — master data used for data-quality auditing.
- `sales_transactions.csv` — eligible sales used by sales analytics and reports.
- `customer_rfm_transactions.csv` — identified-customer transactions used for history and temporal analysis.
- `customer_rfm.csv` — pre-aggregated customer RFM features used by customer analytics and K-Means.

The datasets and generated cleaning logs are intentionally excluded from Git. Obtain them from the project data owner and place the four CSVs here before starting the backend.

The backend's `GET /api/v1/status` endpoint reports whether each required CSV is present. If any are missing, its response lists the filenames and instructs the user to obtain them and put them in this `data/` directory.
