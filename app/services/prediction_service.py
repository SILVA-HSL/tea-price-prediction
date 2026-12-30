
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from app.services.feature_service import (
    INPUT_FEATURES,
    build_prediction_features,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    PROJECT_ROOT
    / "notebooks"
    / "artifacts"
    / "final_random_forest_model.joblib"
)


class PredictionService:

    def __init__(self, historical_data: pd.DataFrame):

        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Model artifact not found: {MODEL_PATH}"
            )

        # Load the saved model artifact
        artifact = joblib.load(MODEL_PATH)

        self.model = artifact["model"]

        # Load model metadata
        self.model_name = artifact.get(
            "model_name", "Random Forest Regressor"
        )

        self.model_version = artifact.get(
            "model_version", "Unknown"
        )

        self.target_column = artifact.get(
            "target_column", "Average Price"
        )

        self.prediction_assumption = artifact.get(
            "prediction_assumption", ""
        )

        self.historical_data = historical_data.copy()

        # Validate model input features
        artifact_features = artifact.get("input_features")

        if artifact_features:
            if artifact_features != INPUT_FEATURES:
                raise ValueError(
                    "Feature mismatch between the model artifact "
                    "and the application feature service."
                )

    def predict(
        self,
        expected_sale_date,
        estate: str,
        tea_grade: str
    ) -> dict:

        # Generate the 15 features required by the model
        features = build_prediction_features(
            expected_sale_date=expected_sale_date,
            estate=estate,
            tea_grade=tea_grade,
            historical_df=self.historical_data
        )

        # Ensure the feature columns match the training order
        features = features[INPUT_FEATURES]

        # Generate prediction
        prediction = self.model.predict(features)

        predicted_price = float(prediction[0])

        if not np.isfinite(predicted_price):
            raise ValueError(
                "The model generated an invalid prediction."
            )

        if predicted_price <= 0:
            raise ValueError(
                "The model generated a non-positive price prediction."
            )

        return {
            "predicted_average_price": predicted_price,
            "model_name": self.model_name,
            "model_version": self.model_version,
            "target_column": self.target_column,
            "prediction_assumption": self.prediction_assumption,
            "input_features": features.to_dict(
                orient="records"
            )[0]
        }
