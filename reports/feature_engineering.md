# Feature Engineering and Data Preprocessing

## 1. Overview

Focused on transforming the cleaned tea sales dataset into a machine-learning-ready dataset. Temporal, categorical and historical price features were generated to capture seasonal patterns and historical pricing behaviour.

The target variable is **Average Price**.

The following columns were excluded from model predictors:
- `Average Price` – target variable.
- `Sold Proceeds` – excluded because it is directly related to Average Price and Sold Kilos.
- `Sold Kilos` – excluded from model inputs as per the agreed project scope.

The model inputs are based on Expected Sale Date, Estate and Tea Grade, together with features derived from historical sales information.

## 2. Temporal Feature Engineering

The original `Sale Date` column was used to generate the following temporal features:

| Feature | Description |
|---|---|
| Year | Sale year |
| Month | Sale month |
| Quarter | Calendar quarter |
| DayOfYear | Day number within the year |
| Month_Sin | Sine transformation of the month |
| Month_Cos | Cosine transformation of the month |

Cyclical encoding was applied to Month using sine and cosine transformations to represent the cyclical nature of months.

## 3. Historical Price Feature Engineering

Historical features were generated separately for each Estate and Tea Grade combination.

The following features were created:

| Feature | Description |
|---|---|
| Previous_Sale_Price | Average Price of the previous sale |
| Rolling_Mean_3 | Mean price of the previous three sales |
| Rolling_Mean_6 | Mean price of the previous six sales |
| Days_Since_Previous_Sale | Number of days since the previous sale |
| Previous_Sale_Count | Number of previous sales for the combination |

All historical features were calculated using previous records only.

A chronological validation confirmed that no historical feature used a sale occurring on the same date or a future date.

## 4. Historical Fallback Strategy

Some Estate and Tea Grade combinations do not have previous sales records. To address this, historical fallback features were introduced.

The following historical averages were calculated:

- Grade_Historical_Mean
- Estate_Historical_Mean
- Overall_Historical_Mean

The fallback hierarchy was:

1. Previous Estate and Tea Grade history.
2. Historical Tea Grade average.
3. Historical Estate average.
4. Overall historical average.
5. No historical information available.

Historical averages were calculated using records from strictly earlier sale dates. Records from the same date were not used to calculate historical values for one another.

Additional features:

- `Has_Previous_Sale`
- `Historical_Fallback_Level`

### Fallback distribution

| Fallback Level | Records |
|---|---:|
| Estate-Grade History | 13,416 |
| Grade History | 99 |
| Estate History | 39 |
| Overall History | 43 |
| No Historical Information | 3 |
| **Total** | **13,600** |

Three records still had no available historical price information. Missing values were handled during preprocessing.

## 5. Final Feature Selection

A total of 15 features were selected.

### Numerical features (12)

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

### Categorical features (3)

- Estate
- Tea Grade
- Historical_Fallback_Level

**Target variable:** `Average Price`

The final feature matrix before preprocessing contained 13,600 records and 15 features.

## 6. Chronological Data Splitting

The dataset was divided chronologically based on unique Sale Dates to prevent future records from entering earlier datasets.

| Dataset | Records | Unique Dates | Date Range |
|---|---:|---:|---|
| Training | 9,577 | 661 | 2022-04-01 to 2025-06-23 |
| Validation | 2,155 | 142 | 2025-06-24 to 2026-02-02 |
| Testing | 1,868 | 142 | 2026-02-03 to 2026-09-02 |
| **Total** | **13,600** | **945** | |

The split was approximately 70% training, 15% validation and 15% testing based on unique sale dates.

The record percentages differ slightly because the split was performed using unique dates rather than individual records.

Validation confirmed:
- No overlapping dates between datasets.
- All records were accounted for.
- The chronological order was preserved.

## 7. Data Preprocessing

A preprocessing pipeline was created using Scikit-learn.

### Numerical preprocessing

- Missing values were handled using median imputation.
- Missing-value indicators were added.
- StandardScaler was applied to numerical features.

### Categorical preprocessing

- Missing values were handled using most-frequent imputation.
- One-Hot Encoding was applied to categorical features.
- `handle_unknown="ignore"` was configured to handle previously unseen categories without raising an encoding error.

One-Hot Encoding was selected because Estate, Tea Grade and Historical_Fallback_Level are nominal categorical variables without a meaningful numerical order.

### Preprocessing results

| Dataset | Processed Shape |
|---|---|
| Training | (9577, 90) |
| Validation | (2155, 90) |
| Testing | (1868, 90) |

The final processed training dataset contained 90 features.

**Missing values after preprocessing: 0**

The preprocessing pipeline was fitted using the training dataset and then applied to the validation and testing datasets.

For subsequent cross-validation and model training, preprocessing will be incorporated into each model pipeline to prevent preprocessing leakage between cross-validation folds.

## 8. Data Leakage Prevention

The following precautions were taken:

1. `Average Price` was excluded from the input features.
2. `Sold Proceeds` was excluded because of its direct relationship with the target.
3. `Sold Kilos` was excluded from model predictors.
4. Historical price features were generated using previous sale records only.
5. Historical fallback averages used strictly earlier sale dates.
6. The dataset was split chronologically.
7. Preprocessing was fitted using training data only.
8. Unseen categorical values are handled using `handle_unknown="ignore"`.

The historical feature generation strategy assumes a rolling prediction scenario: actual prices from earlier completed sales become available before predictions for subsequent sales are made.

## 9. Conclusion

Phase 2 successfully transformed the original dataset into a machine-learning-ready format.

The final dataset contains:
- 13,600 records.
- 15 selected input features before preprocessing.
- 90 processed features after encoding and preprocessing.
- Zero missing values in the processed training data.

The training, validation and testing datasets are now ready for the model development and evaluation phase.