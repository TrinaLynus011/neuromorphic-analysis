import os
import pytest
import numpy as np
import pandas as pd
from uuid import uuid4
from datetime import datetime, timezone

from app.ai.pipeline.preprocessing import ClinicalPreprocessor, DEFAULT_PHYSIOLOGICAL_BASELINE
from app.ai.pipeline.feature_engineering import ClinicalFeatureExtractor
from app.ai.models.logistic_regression import LogisticRegressionModel
from app.ai.models.random_forest import RandomForestModel
from app.ai.models.xgboost import XGBoostModel
from app.ai.models.gradient_boosting import GradientBoostingModel
from app.ai.pipeline.training import TrainingEngine
from app.ai.pipeline.inference import InferenceEngine
from app.services.risk_service import RiskService
from app.database.models.clinical import Patient
from app.database.models.prediction import PredictionModel

def test_clinical_preprocessor_imputation():
    preprocessor = ClinicalPreprocessor()
    df = pd.DataFrame({"heart_rate": [None, 80.0], "age": [45.0, None]})
    imputed = preprocessor.impute_missing(df)
    
    assert imputed["heart_rate"].iloc[0] == DEFAULT_PHYSIOLOGICAL_BASELINE["heart_rate"]
    assert imputed["heart_rate"].iloc[1] == 80.0
    assert imputed["age"].iloc[0] == 45.0
    assert imputed["age"].iloc[1] == DEFAULT_PHYSIOLOGICAL_BASELINE["age"]

def test_clinical_preprocessor_outliers():
    preprocessor = ClinicalPreprocessor()
    # Heart rate boundary is (30, 220). Let's feed extreme values.
    df = pd.DataFrame({"heart_rate": [10.0, 300.0]})
    clipped = preprocessor.handle_outliers(df)
    assert clipped["heart_rate"].iloc[0] == 30.0
    assert clipped["heart_rate"].iloc[1] == 220.0

def test_clinical_preprocessor_scaling():
    preprocessor = ClinicalPreprocessor(scaler_type="standard")
    df = pd.DataFrame({
        "heart_rate": [60.0, 70.0, 80.0],
        "age": [30.0, 40.0, 50.0]
    })
    scaled = preprocessor.fit_transform(df)
    assert scaled["heart_rate"].mean() == pytest.approx(0.0, abs=1e-7)

def test_model_wrappers():
    X = np.random.randn(20, 5)
    y = np.random.randint(0, 2, 20)

    models = [
        LogisticRegressionModel(),
        RandomForestModel(n_estimators=10),
        XGBoostModel(max_depth=2),
        GradientBoostingModel(n_estimators=10)
    ]

    for model in models:
        model.fit(X, y)
        probs = model.predict_proba(X)
        preds = model.predict(X)
        
        assert len(probs) == 20
        assert len(preds) == 20
        assert ((probs >= 0.0) & (probs <= 1.0)).all()
        assert set(preds).issubset({0, 1})

def test_feature_extractor_default():
    patient = Patient(
        id=uuid4(),
        patient_id="PAT-990",
        name="John Doe",
        age=62,
        gender="Male",
        date_of_birth=datetime(1964, 4, 10).date()
    )
    extractor = ClinicalFeatureExtractor()
    features = extractor.extract_features_from_patient(patient)
    
    assert features["age"] == 62.0
    assert features["gender_encoded"] == 2.0 # Male
    assert features["heart_rate"] == DEFAULT_PHYSIOLOGICAL_BASELINE["heart_rate"]
    assert features["previous_risk_score"] == 0.0

@pytest.mark.asyncio
async def test_training_pipeline_synthetic(db_session):
    engine = TrainingEngine(db_session)
    result = await engine.execute_training_pipeline(
        experiment_name="test_experiment",
        architecture_type="logistic_regression",
        hyperparameters={"C": 1.0},
        model_version="1.0.0"
    )
    
    assert "experiment_id" in result
    assert "model_id" in result
    assert "metrics" in result
    assert "roc_auc" in result["metrics"]
    assert "accuracy" in result["metrics"]

def test_classify_risk():
    engine = InferenceEngine(None)
    assert engine.classify_risk(0.1) == "LOW"
    assert engine.classify_risk(0.35) == "MEDIUM"
    assert engine.classify_risk(0.6) == "HIGH"
    assert engine.classify_risk(0.9) == "CRITICAL"
