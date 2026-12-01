import json
import os
from typing import Dict, Any, List, Optional
import numpy as np
from app.config import settings

def _json_default(obj):
    if isinstance(obj, (np.integer, int)):
        return int(obj)
    if isinstance(obj, (np.floating, float)):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    return str(obj)

class ExperimentStore:
    """
    SRS NFR-04, NFR-06, AC-07:
    Persistent storage for experiment history, model evaluations, and recommendations.
    Ensures experiment data remains available after server restarts.
    """
    _experiments: Dict[str, Dict[str, Any]] = {}
    _evaluations: Dict[str, Dict[str, Any]] = {}
    _recommendations: Dict[str, List[Dict[str, Any]]] = {}
    _is_initialized: bool = False
    
    @classmethod
    def initialize(cls):
        if cls._is_initialized:
            return
            
        file_path = str(settings.EXPERIMENTS_FILE)
        if os.path.exists(file_path):
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    cls._experiments = data.get("experiments", {})
                    cls._evaluations = data.get("evaluations", {})
                    cls._recommendations = data.get("recommendations", {})
                    print(f"[ExperimentStore] Loaded {len(cls._experiments)} saved experiment(s).")
            except Exception as e:
                print(f"[ExperimentStore] Warning: Failed to read experiment history file: {e}")
                cls._experiments = {}
                cls._evaluations = {}
                cls._recommendations = {}
        cls._is_initialized = True

    @classmethod
    def _persist(cls):
        file_path = str(settings.EXPERIMENTS_FILE)
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump({
                    "experiments": cls._experiments,
                    "evaluations": cls._evaluations,
                    "recommendations": cls._recommendations
                }, f, indent=2, default=_json_default)
        except Exception as e:
            print(f"[ExperimentStore] Failed to save to persistent file: {e}")

    @classmethod
    def save_experiment(
        cls,
        experiment: Dict[str, Any],
        evaluation: Dict[str, Any],
        recommendations: Optional[List[Dict[str, Any]]] = None
    ):
        exp_id = str(experiment["id"])
        cls._experiments[exp_id] = experiment
        cls._evaluations[exp_id] = evaluation
        if recommendations is not None:
            cls._recommendations[exp_id] = recommendations
        cls._persist()

    @classmethod
    def list_experiments(cls) -> List[Dict[str, Any]]:
        # Sort by most recent
        exps = list(cls._experiments.values())
        exps.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        return exps

    @classmethod
    def get_experiment(cls, exp_id: str) -> Optional[Dict[str, Any]]:
        return cls._experiments.get(exp_id)

    @classmethod
    def get_evaluation(cls, exp_id: str) -> Optional[Dict[str, Any]]:
        return cls._evaluations.get(exp_id)

    @classmethod
    def get_recommendations(cls, exp_id: str) -> Optional[List[Dict[str, Any]]]:
        return cls._recommendations.get(exp_id)

    @classmethod
    def get_latest_experiment_id(cls) -> Optional[str]:
        exps = cls.list_experiments()
        if exps:
            return exps[0]["id"]
        return None
