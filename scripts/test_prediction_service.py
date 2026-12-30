
import sys
from pathlib import Path

import pandas as pd

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.services.feature_service import load_historical_data
from app.services.prediction_service import PredictionService


print("=" * 65)
print("RANDOM FOREST PREDICTION SERVICE TEST")
print("=" * 65)

# Load historical data
historical_data = load_historical_data()

# Initialize prediction service
prediction_service = PredictionService(
    historical_data=historical_data
)

# Test prediction inputs
expected_sale_date = "2026-09-03"
estate = "SHANNON"
tea_grade = "SILVER TIPS"

print("\nPrediction inputs")
print("-" * 30)
print("Expected Sale Date:", expected_sale_date)
print("Estate:", estate)
print("Tea Grade:", tea_grade)

# Generate prediction
result = prediction_service.predict(
    expected_sale_date=expected_sale_date,
    estate=estate,
    tea_grade=tea_grade
)

print("\nPrediction result")
print("-" * 30)

print(
    "Predicted Average Price:",
    f"{result['predicted_average_price']:,.2f}"
)

print("Model:", result["model_name"])
print("Model Version:", result["model_version"])

print("\nGenerated feature count:")
print(len(result["input_features"]))

assert result["predicted_average_price"] > 0
assert len(result["input_features"]) == 15
assert result["model_name"] == "Random Forest Regressor"
assert result["model_version"] == "1.0.0"

print("\n" + "=" * 65)
print("PREDICTION SERVICE TEST PASSED!")
print("=" * 65)
