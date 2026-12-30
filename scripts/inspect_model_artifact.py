
import joblib
import os

MODEL_PATH = "notebooks/artifacts/final_random_forest_model.joblib"

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

artifact = joblib.load(MODEL_PATH)

print("=" * 60)
print("FINAL RANDOM FOREST MODEL INSPECTION")
print("=" * 60)

print("\nArtifact keys:")
for key in artifact.keys():
    print(f"- {key}")

print("\nModel information:")
print("Model name:", artifact.get("model_name"))
print("Version:", artifact.get("version"))
print("Target:", artifact.get("target_column"))

print("\nNumerical features:")
for feature in artifact.get("numerical_features", []):
    print("-", feature)

print("\nCategorical features:")
for feature in artifact.get("categorical_features", []):
    print("-", feature)

print("\nAll input features:")
for feature in artifact.get("input_features", []):
    print("-", feature)

model = artifact["model"]

print("\nPipeline steps:")
for step_name, step_object in model.steps:
    print(f"- {step_name}: {type(step_object).__name__}")

print("\nModel inspection completed!")
