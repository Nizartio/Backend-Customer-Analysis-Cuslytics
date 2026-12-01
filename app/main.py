from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app.config import settings
from app.services.data_loader import DatasetManager
from app.services.experiment_store import ExperimentStore
from app.ml_engine.segmentation import execute_kmeans_pipeline
from app.api.v1.router import api_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"[{settings.PROJECT_NAME}] Starting application...")
    try:
        # 1. Load the configured cleaned transaction dataset and its derived data files
        DatasetManager.load_dataset()
        
        # 2. Initialize persistent experiment history store
        ExperimentStore.initialize()
        
        # 3. Train a baseline when no experiment exists for the configured dataset
        latest_id = ExperimentStore.get_latest_experiment_id()
        latest_evaluation = ExperimentStore.get_evaluation(latest_id) if latest_id else None
        latest_dataset = (
            latest_evaluation.get("experiment", {}).get("datasetFile")
            if latest_evaluation
            else None
        )
        if latest_dataset != settings.DATA_PATH.name:
            print(f"[{settings.PROJECT_NAME}] Preparing baseline K-Means experiment (K=4)...")
            rfm = DatasetManager.get_rfm_data()
            date_range = DatasetManager.get_date_range()
            execute_kmeans_pipeline(rfm, k=4, random_seed=settings.DEFAULT_RANDOM_SEED, date_range=date_range)
            print(f"[{settings.PROJECT_NAME}] Baseline K=4 model ready.")
            
    except Exception as e:
        print(f"[{settings.PROJECT_NAME}] Warning during startup: {e}")
        
    yield
    print(f"[{settings.PROJECT_NAME}] Shutting down CusLytics server...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    description="Customer Analytics & Continuous ML Studio API (SRS CSIS Compliant)",
    lifespan=lifespan
)

# Configure CORS so the React / Vite frontend can access all endpoints
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API V1 Router
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
def read_root():
    return RedirectResponse(url="/docs")

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "datasetReady": DatasetManager.is_ready()
    }
