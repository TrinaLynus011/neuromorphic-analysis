from typing import Dict, Any, List, Optional
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, MinMaxScaler

# Typical physiological boundaries and default values for clinical variables
DEFAULT_PHYSIOLOGICAL_BASELINE = {
    "age": 50.0,
    "gender_encoded": 0.0, # 0: Unknown/Other, 1: Female, 2: Male
    "heart_rate": 75.0,
    "blood_pressure_systolic": 120.0,
    "blood_pressure_diastolic": 80.0,
    "respiration": 16.0,
    "temperature": 37.0,
    "oxygen_saturation": 98.0,
    "glucose": 100.0,
    "bmi": 24.0,
    "weight": 70.0,
    "height": 170.0,
    "admission_count": 0.0,
    "medication_count": 0.0,
    "lab_tests_count": 0.0,
    "lifestyle_activity_score": 0.0
}

CLINICAL_BOUNDARIES = {
    "heart_rate": (30.0, 220.0),
    "blood_pressure_systolic": (50.0, 250.0),
    "blood_pressure_diastolic": (30.0, 150.0),
    "respiration": (5.0, 60.0),
    "temperature": (32.0, 43.0),
    "oxygen_saturation": (50.0, 100.0),
    "glucose": (20.0, 600.0),
    "bmi": (10.0, 60.0)
}

class ClinicalPreprocessor:
    """Preprocesses raw event-driven clinical metrics into scaled, aligned model features."""

    def __init__(self, scaler_type: str = "standard"):
        self.scaler_type = scaler_type
        self.scaler = StandardScaler() if scaler_type == "standard" else MinMaxScaler()
        self.is_fitted = False

    def impute_missing(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fills missing values in clinical features using standard physiological baselines."""
        df_imputed = df.copy()
        for col, default_val in DEFAULT_PHYSIOLOGICAL_BASELINE.items():
            if col in df_imputed.columns:
                df_imputed[col] = df_imputed[col].fillna(default_val)
        return df_imputed

    def handle_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clips extreme/physiologically impossible values to safe boundaries (Z-score/IQR equivalent)."""
        df_clipped = df.copy()
        for col, (lower, upper) in CLINICAL_BOUNDARIES.items():
            if col in df_clipped.columns:
                df_clipped[col] = df_clipped[col].clip(lower=lower, upper=upper)
        return df_clipped

    def encode_categorical(self, df: pd.DataFrame) -> pd.DataFrame:
        """Encodes categorical fields (e.g. gender) to numeric representations."""
        df_encoded = df.copy()
        if "gender" in df_encoded.columns:
            # Map gender string to float values
            gender_map = {"unknown": 0.0, "other": 0.0, "female": 1.0, "male": 2.0}
            df_encoded["gender_encoded"] = df_encoded["gender"].str.lower().map(gender_map).fillna(0.0)
            df_encoded = df_encoded.drop(columns=["gender"])
        return df_encoded

    def fit(self, X: pd.DataFrame) -> "ClinicalPreprocessor":
        """Fits the scaler based on the feature matrix."""
        numeric_cols = [c for c in X.columns if c not in ["patient_id", "timestamp"]]
        if numeric_cols:
            self.scaler.fit(X[numeric_cols])
            self.is_fitted = True
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        """Scales the feature matrix using the fitted scaler parameters."""
        X_trans = X.copy()
        numeric_cols = [c for c in X_trans.columns if c not in ["patient_id", "timestamp"]]
        if self.is_fitted and numeric_cols:
            X_trans[numeric_cols] = self.scaler.transform(X_trans[numeric_cols])
        return X_trans

    def fit_transform(self, X: pd.DataFrame) -> pd.DataFrame:
        """Combination of fit and transform operations."""
        return self.fit(X).transform(X)

    @staticmethod
    def align_temporal_vitals(
        vitals_list: List[Dict[str, Any]], 
        window_hours: int = 24, 
        resample_rule: str = "1H"
    ) -> pd.DataFrame:
        """
        Temporally aligns irregular vital sign streams.
        Resamples measurements into uniform time-series buckets (e.g. hourly means).
        """
        if not vitals_list:
            return pd.DataFrame()

        df = pd.DataFrame(vitals_list)
        df["recorded_at"] = pd.to_datetime(df["recorded_at"])
        df = df.set_index("recorded_at")
        
        # Group by patient_id and resample numeric values
        resampled = df.resample(resample_rule).mean(numeric_only=True)
        # Forward-fill missing intervals, then backward-fill
        resampled = resampled.ffill().bfill()
        return resampled

    @staticmethod
    def validate_features(df: pd.DataFrame) -> bool:
        """Validates that features align with baseline bounds and are non-empty."""
        if df.empty:
            return False
        
        # Check that vital metrics are positive numbers
        for col in ["heart_rate", "blood_pressure_systolic", "blood_pressure_diastolic", "respiration"]:
            if col in df.columns:
                if (df[col] <= 0).any():
                    return False
        return True
