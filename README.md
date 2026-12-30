# Tea Price Prediction System

A machine learning-based web application for predicting tea auction average prices using historical tea sales data. The system uses a trained Random Forest Regressor to estimate the Average Price based on the expected sale date, estate, tea grade, and historical price information.

The application also provides a separate estimated sale proceeds calculator based on the predicted average price and expected sold quantity.

---

## 1. Project Overview

The Tea Price Prediction System aims to support tea sales planning by providing estimated average prices for upcoming sales.

Users provide:

- Expected Sale Date
- Estate
- Tea Grade

The trained machine learning model generates the predicted Average Price.

Users can then enter the expected Sold Kilos to calculate:

**Estimated Sale Proceeds = Predicted Average Price × Expected Sold Kilos**

Sold Kilos and Sold Proceeds are not used as machine learning model inputs. The proceeds calculation is performed separately after generating the price prediction.

### Key Features

- Historical tea sales data processing.
- Temporal and historical feature engineering.
- Multiple machine learning model comparisons.
- Time-aware cross-validation and hyperparameter tuning.
- Random Forest price prediction.
- FastAPI backend.
- HTML, CSS and JavaScript frontend.
- Estimated sale proceeds calculation.
- Input validation and error handling.
- Clear All functionality.
- Model name and version display.

---

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Model Persistence | Joblib |
| Backend Framework | FastAPI |
| ASGI Server | Uvicorn |
| Frontend | HTML, CSS, JavaScript |
| Data Source | Microsoft Excel |
| Model | Random Forest Regressor |

---

## 3. Project Structure

```text
tea-price-prediction/
│
├── app/
│   ├── main.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── feature_service.py
│   │   └── prediction_service.py
│   │
│   ├── templates/
│   │   └── index.html
│   │
│   └── static/
│       ├── css/
│       │   └── style.css
│       │
│       └── js/
│           └── app.js
│
├── artifacts/
│   ├── final_random_forest_model.joblib
│   └── modeling_data.joblib
│
├── data/
│   └── raw/
│       └── sale_data.xlsx
│
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   ├── 02_feature_engineering.ipynb
│   └── 03_model_development.ipynb
│
├── reports/
│   ├── data_understanding.md
│   ├── feature_engineering.md
│   ├── hyperparameter_tuning.md
│   └── model_evaluation_and_recommendation.md
│
├── scripts/
│   ├── inspect_model_artifact.py
│   ├── prepare_application.py
│   ├── test_feature_service.py
│   └── test_prediction_service.py
│
├── requirements.txt
└── README.md
```

*This structure describes the intended project organization. Keep any additional files already present in your project.*

---

## 4. Dataset Description

The project uses historical tea sales records containing 13,600 observations and seven original columns.

| Column | Description |
|---|---|
| Sale Year/Month | Year and month associated with the sale |
| Sale Date | Actual sale date |
| Estate | Tea-producing estate |
| Tea Grade | Classification of tea |
| Sold Kilos | Quantity sold |
| Sold Proceeds | Total proceeds from the sale |
| Average Price | Average selling price; prediction target |

### Dataset Summary

| Attribute | Value |
|---|---:|
| Total Records | 13,600 |
| Original Features | 7 |
| Unique Estates | 12 |
| Unique Tea Grades | 59 |
| Date Range | 2022-04-01 to 2026-09-02 |
| Missing Values | 0 |
| Exact Duplicate Records | 0 |

The original dataset is retained separately from the engineered modeling dataset.

**Data confidentiality:** The source dataset contains confidential business information. It should remain in the authorized local project environment and must not be published in a public repository.

---

## 5. Data Preprocessing and Feature Engineering

The original dataset was examined for missing values, duplicate records, invalid values, date inconsistencies and unusual price observations.

Potentially high-priced observations were retained because premium tea grades can legitimately have substantially higher prices.

### 5.1 Temporal Features

The following features were generated from Sale Date:

- Year
- Month
- Quarter
- DayOfYear
- Month_Sin
- Month_Cos

Cyclical encoding was applied to the month variable to represent the relationship between December and January.

### 5.2 Historical Features

Historical price information was engineered using Estate and Tea Grade combinations.

| Feature | Description |
|---|---|
| Previous_Sale_Price | Most recent previous sale price |
| Rolling_Mean_3 | Mean price of the previous three sales |
| Rolling_Mean_6 | Mean price of the previous six sales |
| Days_Since_Previous_Sale | Days since the previous sale |
| Previous_Sale_Count | Number of previous sales |
| Has_Previous_Sale | Indicates whether previous Estate-Grade history exists |

### 5.3 Historical Fallback Strategy

When an Estate-Grade combination has no previous sale history, historical averages are used in the following order:

1. Grade History
2. Estate History
3. Overall History
4. No Historical Information

The `Historical_Fallback_Level` feature identifies the source of the historical information.

Historical features use only records from dates strictly earlier than the expected sale date. Records from the same date or future dates are not used.

### 5.4 Final Model Features

The final model uses 15 features:

**Numerical features (12):**

- Year
- Month
- Quarter
- DayOfYear
- Month_Sin
- Month_Cos
- Previous_Sale_Price
- Rolling_Mean_3
- Rolling_Mean_6
- Days_Since_Previous_Sale
- Previous_Sale_Count
- Has_Previous_Sale

**Categorical features (3):**

- Estate
- Tea Grade
- Historical_Fallback_Level

`Sold Kilos`, `Sold Proceeds` and the target variable `Average Price` are excluded from model inputs.

---

## 6. Model Development

Several regression algorithms were evaluated to identify a suitable model.

The initial comparison included:

- Median Baseline
- Ridge Regression
- Random Forest Regressor
- Extra Trees Regressor
- Gradient Boosting Regressor
- XGBoost
- LightGBM
- Artificial Neural Network (ANN)

### 6.1 Dataset Splitting

The dataset was divided chronologically using unique Sale Dates.

| Dataset | Records | Date Range |
|---|---:|---|
| Training | 9,577 | 2022-04-01 to 2025-06-23 |
| Validation | 2,155 | 2025-06-24 to 2026-02-02 |
| Testing | 1,868 | 2026-02-03 to 2026-09-02 |
| **Total** | **13,600** | |

This approach preserves the temporal order of the observations and avoids randomly mixing past and future records.

### 6.2 Hyperparameter Tuning

Randomized Search with five-fold expanding-window time-aware cross-validation was applied to:

- Random Forest
- Extra Trees
- Gradient Boosting

Twenty parameter candidates were evaluated across five folds for each model.

Mean Absolute Error (MAE) was used as the model selection metric.

### 6.3 Selected Model

**Random Forest Regressor**

Selected hyperparameters:

| Parameter | Value |
|---|---:|
| n_estimators | 249 |
| max_depth | 15 |
| max_features | 0.7 |
| min_samples_split | 5 |
| min_samples_leaf | 1 |

The final model was refitted using the combined training and validation datasets, containing 11,732 records.

---

## 7. Model Evaluation

The selected Random Forest model was evaluated using the untouched chronological test dataset.

### Final Test Results

| Evaluation Metric | Result |
|---|---:|
| Mean Absolute Error (MAE) | 247.7042 |
| Root Mean Squared Error (RMSE) | 1,431.8601 |
| Mean Absolute Percentage Error (MAPE) | 13.2749% |
| R² Score | 0.7334 |

### Interpretation

- MAE represents the average absolute difference between actual and predicted prices.
- RMSE gives greater weight to larger prediction errors.
- MAPE represents the average absolute percentage error.
- R² indicates the proportion of target variance explained by the model.

The final test performance is weaker than the validation performance. In particular, the model showed higher prediction errors for some Estates, including Shannon and Waltrim, and for certain premium grades.

Therefore, the model should be considered a prediction-support tool rather than a guarantee of future selling prices.

For detailed evaluation results, refer to:

- `reports/hyperparameter_tuning.md`
- `reports/model_evaluation_and_recommendation.md`

---

## 8. Model Artifact

The final trained model is stored at:

```text
notebooks/artifacts/final_random_forest_model.joblib
```

The artifact contains:

- Trained preprocessing and prediction pipeline.
- Model name.
- Model version.
- Target column.
- Numerical and categorical feature definitions.
- Complete input feature list.
- Selected hyperparameters.
- Test evaluation metrics.
- Training and test record counts.
- Training timestamp.
- Prediction assumption.

| Attribute | Value |
|---|---|
| Model | Random Forest Regressor |
| Version | 1.0.0 |
| Target | Average Price |
| Input Features | 15 |

The preprocessing pipeline is packaged with the model so that inference uses the same preprocessing approach as model development.

---

## 9. Application Architecture

The application follows a simple client-server architecture.

```text
          USER
            |
            v
     HTML / CSS / JS
            |
            v
        FastAPI
            |
            v
    Prediction Service
            |
            +-------------------+
            |                   |
            v                   v
    Feature Service       Model Artifact
            |                   |
            v                   v
    Historical Dataset    Random Forest
            |                   |
            +---------+---------+
                      |
                      v
             Predicted Average Price
                      |
                      v
             Proceeds Calculation
                      |
                      v
                USER INTERFACE
```

### Main Components

**Frontend**

Provides the prediction form, displays prediction results, accepts expected Sold Kilos, and displays estimated proceeds.

**FastAPI Backend**

Handles HTTP requests, validates inputs, coordinates prediction operations and returns JSON responses.

**Feature Service**

Loads historical sales information and generates the required 15 model features.

**Prediction Service**

Loads the trained model artifact and generates Average Price predictions.

**Proceeds Calculation**

Calculates estimated proceeds separately using the predicted price and expected Sold Kilos.

---

## 10. API Endpoints

The application exposes the following endpoints.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Loads the web application |
| GET | `/api/options` | Returns available Estates and Tea Grades |
| POST | `/api/predict` | Generates an Average Price prediction |
| POST | `/api/calculate-proceeds` | Calculates estimated sale proceeds |
| GET | `/api/health` | Checks application and service status |

### 10.1 Get Prediction Options

**Endpoint:** `GET /api/options`

Returns the available Estate and Tea Grade options used by the frontend dropdowns.

### 10.2 Generate Price Prediction

**Endpoint:** `POST /api/predict`

Example request:

```json
{
    "expected_sale_date": "2026-09-03",
    "estate": "SHANNON",
    "tea_grade": "SILVER TIPS"
}
```

The response includes the predicted Average Price and model metadata, including the model name and version.

Sold Kilos is deliberately excluded from this request.

### 10.3 Calculate Estimated Proceeds

**Endpoint:** `POST /api/calculate-proceeds`

Example request:

```json
{
    "predicted_average_price": 14385.26,
    "expected_sold_kilos": 1000
}
```

Calculation:

```text
Estimated Sale Proceeds
    = Predicted Average Price × Expected Sold Kilos

    = 14,385.26 × 1,000

    = 14,385,260.00
```

The endpoint returns the estimated sale proceeds.

### 10.4 Health Check

**Endpoint:** `GET /api/health`

Provides the application health information, including model and historical data loading status.

Interactive API documentation is available through FastAPI at:

```text
http://127.0.0.1:8000/docs
```

---

## 11. Installation and Execution

### Prerequisites

- Python installed on the local machine.
- Access to the project source files.
- Historical dataset in the expected location.
- Trained model artifact.

### Step 1: Clone or obtain the project

Open a terminal and navigate to the project directory.

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Verify required files

Ensure that the following files exist:

```text
data/raw/sale_data.xlsx
notebooks/artifacts/final_random_forest_model.joblib
```

### Step 5: Start the application

Run the following command from the project root:

```bash
uvicorn app.main:app --reload
```

### Step 6: Open the application

Open the following address in a browser:

```text
http://127.0.0.1:8000
```

To access the API documentation:

```text
http://127.0.0.1:8000/docs
```

---

## 12. Application Workflow

1. Open the Tea Price Prediction System.
2. Select the Expected Sale Date.
3. Select an Estate.
4. Select a Tea Grade.
5. Click **Predict Average Price**.
6. View the predicted Average Price and model information.
7. Enter the expected Sold Kilos.
8. Click **Calculate Estimated Proceeds**.
9. View the estimated sale proceeds.
10. Use **Clear All** to reset the form and results.

---

## 13. Testing

The following components have been tested during application development:

| Component | Test |
|---|---|
| Historical Feature Service | Feature generation and 15-feature validation |
| Prediction Service | Saved model loading and prediction |
| FastAPI Backend | API endpoint functionality |
| Frontend | API integration and result rendering |
| Proceeds Calculator | Separate proceeds calculation |
| Clear All | Resetting inputs and displayed results |

The feature service and prediction service tests are available in the `scripts/` directory.

---

## 14. Limitations and Future Improvements

### Current Limitations

- Prediction accuracy varies between Estates and Tea Grades.
- Premium grades can experience substantial prediction errors.
- Unusual price movements may not be captured effectively by the model.
- The final test performance is weaker than the validation performance.
- The model relies on historical information being available and representative of future sales.
- Historical features follow a rolling one-step prediction assumption.

### Future Improvements

- Regular model performance monitoring.
- Periodic model retraining with newly available sales records.
- Further investigation of premium-grade prediction errors.
- Estate-specific and Grade-specific performance analysis.
- Improved handling of unusual price movements.
- Prediction confidence or uncertainty estimation.
- Model version and prediction history management.

---

## 15. Important Disclaimer

The predicted Average Price and estimated sale proceeds are model-generated estimates based on historical information.

Actual selling prices and proceeds may differ due to market conditions, tea quality, demand, supply, and other business factors.

The application is intended to support decision-making and should not be treated as a guarantee of future sale prices.

---

## 16. Conclusion

The Tea Price Prediction System combines historical data analysis, feature engineering, machine learning, and web application development to provide an integrated tea price prediction solution.

The final implementation uses a Random Forest Regressor integrated with a FastAPI backend and a lightweight HTML, CSS and JavaScript frontend.

The application provides a practical interface for generating Average Price predictions and calculating estimated sale proceeds while maintaining a clear separation between machine learning inputs and quantity-based financial calculations.