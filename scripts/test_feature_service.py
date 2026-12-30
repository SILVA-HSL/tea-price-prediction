
import sys
from pathlib import Path

import pandas as pd

# Allow importing application services
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.services.feature_service import (
    load_historical_data,
    build_prediction_features,
    INPUT_FEATURES
)


# --------------------------------------------------
# 1. Load historical data
# --------------------------------------------------

history_df = load_historical_data()

print("=" * 65)
print("HISTORICAL FEATURE SERVICE TEST")
print("=" * 65)

print("\nHistorical dataset loaded successfully!")
print("Records:", len(history_df))
print(
    "Date range:",
    history_df["Sale Date"].min(),
    "to",
    history_df["Sale Date"].max()
)


# --------------------------------------------------
# 2. Select an existing Estate and Grade
# --------------------------------------------------

sample_row = history_df.iloc[0]

estate = sample_row["Estate"]
tea_grade = sample_row["Tea Grade"]

# Use a future date after all historical records
expected_date = (
    history_df["Sale Date"].max()
    + pd.Timedelta(days=1)
)

print("\nPrediction test inputs")
print("----------------------")
print("Expected Sale Date:", expected_date.date())
print("Estate:", estate)
print("Tea Grade:", tea_grade)


# --------------------------------------------------
# 3. Generate prediction features
# --------------------------------------------------

feature_df = build_prediction_features(
    expected_sale_date=expected_date,
    estate=estate,
    tea_grade=tea_grade,
    historical_df=history_df
)


# --------------------------------------------------
# 4. Validate generated features
# --------------------------------------------------

print("\nGenerated features")
print("------------------")

print(feature_df.T)

assert feature_df.shape == (1, 15), (
    "Incorrect feature matrix shape!"
)

assert feature_df.columns.tolist() == INPUT_FEATURES, (
    "Feature order or names do not match the model!"
)

assert feature_df["Estate"].iloc[0] == estate
assert feature_df["Tea Grade"].iloc[0] == tea_grade

assert feature_df["Previous_Sale_Count"].iloc[0] >= 0

assert feature_df["Historical_Fallback_Level"].iloc[0] in [
    "Estate-Grade History",
    "Grade History",
    "Estate History",
    "Overall History",
    "No Historical Information"
]

print("\n" + "=" * 65)
print("FEATURE SERVICE TEST PASSED!")
print("Generated feature count:", feature_df.shape[1])
print("Feature matrix shape:", feature_df.shape)
print("=" * 65)
