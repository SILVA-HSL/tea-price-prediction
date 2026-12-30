
import os
import joblib
import pandas as pd

MODEL_PATH = "notebooks/artifacts/final_random_forest_model.joblib"
DATA_PATH = "data/raw/sale_data.xlsx"

# --------------------------------------------------
# 1. Update model version
# --------------------------------------------------

artifact = joblib.load(MODEL_PATH)

artifact["model_version"] = "1.0.0"

joblib.dump(artifact, MODEL_PATH)

print("MODEL METADATA UPDATED")
print("----------------------")
print("Model:", artifact["model_name"])
print("Version:", artifact["model_version"])
print("Target:", artifact["target_column"])

# --------------------------------------------------
# 2. Inspect source dataset structure
# --------------------------------------------------

if not os.path.exists(DATA_PATH):
    raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

df = pd.read_excel(DATA_PATH)

print("\nSOURCE DATASET STRUCTURE")
print("------------------------")

print("Dataset shape:", df.shape)

print("\nColumn names and data types:")
for column, dtype in df.dtypes.items():
    print(f"{column}: {dtype}")

print("\nApplication preparation completed!")
