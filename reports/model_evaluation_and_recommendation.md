# Model Evaluation and Recommendation

## 1. Objective

This document records the evaluation of the regression models developed to predict **Average Price** for tea sales. The evaluation considers overall predictive accuracy, temporal generalisation, performance across Estates and Tea Grades, unusual/high-value grades, and practical suitability for future OLAX integration.

The target variable was `Average Price`. `Sold Proceeds` and `Sold Kilos` were excluded from the model input features.

## 2. Dataset split

The dataset was divided chronologically by unique sale dates.

| Dataset | Records | Unique dates | Date range |
|---|---:|---:|---|
| Training | 9,577 | 661 | 2022-04-01 – 2025-06-23 |
| Validation | 2,155 | 142 | 2025-06-24 – 2026-02-02 |
| Test | 1,868 | 142 | 2026-02-03 – 2026-09-02 |
| **Total** | **13,600** | **945** | **2022-04-01 – 2026-09-02** |

The validation dataset was used for model comparison and selection. The test dataset remained untouched until the final Random Forest model had been selected.

## 3. Evaluation metrics

The following metrics were used:

- **MAE:** Mean Absolute Error. Represents the average absolute difference between actual and predicted prices, in the target's price units.
- **RMSE:** Root Mean Squared Error. Penalises larger prediction errors more heavily.
- **MAPE:** Mean Absolute Percentage Error. Expresses the average absolute error as a percentage of the actual value. It can become very large when actual values are small.
- **R²:** Coefficient of determination. Measures the proportion of target variance explained by the model relative to a mean-prediction baseline.

Lower MAE, RMSE and MAPE values indicate better performance. Higher R² values indicate better performance.

## 4. Initial model comparison – validation dataset

The initial model comparison included the baseline, Ridge Regression, Random Forest, Extra Trees, Gradient Boosting, XGBoost, LightGBM and ANN.

| Model | Validation MAE | Validation RMSE | Validation MAPE (%) | Validation R² |
|---|---:|---:|---:|---:|
| Median Baseline | 701.59 | 3,662.84 | 20.40 | -0.0225 |
| Ridge Regression | 240.29 | 773.29 | 16.45 | 0.9544 |
| Random Forest | 144.03 | 680.18 | 6.97 | 0.9647 |
| Extra Trees | 154.77 | 715.19 | 7.42 | 0.9610 |
| Gradient Boosting | **143.28** | 731.16 | 7.48 | 0.9593 |
| XGBoost | 159.06 | 757.32 | 7.77 | 0.9563 |
| LightGBM | 169.84 | 829.71 | 7.65 | 0.9475 |
| ANN | 2,771.02 | 4,694.35 | 233.42 | -0.6796 |

Gradient Boosting achieved the lowest initial validation MAE, while Random Forest achieved the lowest validation RMSE and MAPE and the highest R² among the initial models. The ANN performed poorly on this dataset.

## 5. Tuned model comparison – validation dataset

Random Forest, Extra Trees and Gradient Boosting were tuned using Randomized Search with five-fold expanding-window time-aware cross-validation.

| Tuned model | Validation MAE | Validation RMSE | Validation MAPE (%) | Validation R² |
|---|---:|---:|---:|---:|
| Random Forest | **140.5234** | **675.2723** | **6.7364** | **0.965246** |
| Extra Trees | 150.8346 | 703.8703 | 7.5259 | 0.962240 |
| Gradient Boosting | 159.8591 | 785.4288 | 9.2127 | 0.952983 |

The tuned Random Forest achieved the best validation results across all four reported metrics among the tuned models.

## 6. Training, validation and test comparison

The following table consolidates the results available from the recorded experiments.

**Reporting limitation:** The recorded results contain the initial validation metrics for all models, tuned validation metrics for three models, and the final test metrics for the selected Random Forest. Training metrics for every individual model and test metrics for every unselected model are not available in the recorded experiment outputs. These cells are explicitly marked as not recorded; they must not be interpreted as zero or as evidence that the models were evaluated on those datasets.

| Model / configuration | Training metrics | Validation metrics | Test metrics |
|---|---|---|---|
| Median Baseline | MAE 964.78; RMSE 4,518.18; MAPE 27.45%; R² -0.0277 | MAE 701.59; RMSE 3,662.84; MAPE 20.40%; R² -0.0225 | Not recorded |
| Ridge Regression | Not recorded | MAE 240.29; RMSE 773.29; MAPE 16.45%; R² 0.9544 | Not recorded |
| Random Forest – initial | Not recorded | MAE 144.03; RMSE 680.18; MAPE 6.97%; R² 0.9647 | Not separately evaluated |
| Extra Trees – initial | Not recorded | MAE 154.77; RMSE 715.19; MAPE 7.42%; R² 0.9610 | Not recorded |
| Gradient Boosting – initial | Not recorded | MAE 143.28; RMSE 731.16; MAPE 7.48%; R² 0.9593 | Not recorded |
| XGBoost | Not recorded | MAE 159.06; RMSE 757.32; MAPE 7.77%; R² 0.9563 | Not recorded |
| LightGBM | Not recorded | MAE 169.84; RMSE 829.71; MAPE 7.65%; R² 0.9475 | Not recorded |
| ANN | Not recorded | MAE 2,771.02; RMSE 4,694.35; MAPE 233.42%; R² -0.6796 | Not recorded |
| Random Forest – tuned, before final refit | Not recorded | MAE 140.52; RMSE 675.27; MAPE 6.74%; R² 0.9652 | Final pipeline evaluated after refit below |
| **Random Forest – final refitted pipeline** | Fitted on 11,732 combined training and validation records; training metrics not recorded | Selection-stage validation metrics above | **MAE 247.7042; RMSE 1,431.8601; MAPE 13.2749%; R² 0.7334** |

The final Random Forest pipeline was refitted using the combined training and validation datasets (11,732 records). It was then evaluated once on the held-out test dataset (1,868 records).

The training metrics of the final refitted pipeline were not retained in the results supplied for this report. The validation metrics shown are the selection-stage validation results before the final refit; they should not be represented as metrics calculated from the refitted pipeline.

## 7. Final test evaluation – selected Random Forest

| Metric | Validation (selection stage) | Final test |
|---|---:|---:|
| MAE | 140.5234 | 247.7042 |
| RMSE | 675.2723 | 1,431.8601 |
| MAPE (%) | 6.7364 | 13.2749 |
| R² | 0.9652 | 0.7334 |

The test MAE is higher than the validation MAE, and the test R² is lower. This indicates that the model generalises less effectively to the later test period than the validation results alone suggested.

This difference is important and should be reported transparently. It may reflect temporal changes in the price distribution and the presence of unusual observations in some Estate/Grade combinations. The test results were not used to retune the model.

## 8. Performance by Estate

### 8.1 Validation dataset

| Estate | Records | MAE | RMSE | MAPE (%) |
|---|---:|---:|---:|---:|
| SHANNON | 80 | 979.35 | 2,653.87 | 15.13 |
| WALTRIM | 192 | 197.00 | 1,112.40 | 6.53 |
| KENILWORTH | 334 | 181.25 | 390.29 | 12.32 |
| AGRAKANDA | 201 | 127.63 | 363.99 | 5.43 |
| HENFOLD | 177 | 115.15 | 404.28 | 4.75 |
| STRATHDON | 163 | 94.93 | 449.17 | 4.28 |
| VELLAIOYA | 143 | 91.64 | 484.44 | 4.47 |
| TANGAKELLE | 284 | 84.12 | 138.11 | 7.12 |
| ABBOTSLEIGH | 160 | 52.76 | 77.82 | 4.89 |
| DICKOYA | 210 | 49.33 | 63.50 | 4.11 |
| CAROLINA | 123 | 45.53 | 102.68 | 3.48 |
| OUVAHKELLERT | 88 | 36.54 | 49.90 | 6.52 |

Shannon had the largest validation errors by a substantial margin. Waltrim and Kenilworth also had higher errors than most Estates.

### 8.2 Test dataset

| Estate | Records | MAE | RMSE | MAPE (%) |
|---|---:|---:|---:|---:|
| SHANNON | 20 | 7,745.97 | 8,567.03 | 311.57 |
| WALTRIM | 197 | 783.74 | 3,420.75 | 25.47 |
| KENILWORTH | 280 | 192.73 | 363.72 | 14.20 |
| TANGAKELLE | 274 | 118.16 | 167.23 | 11.70 |
| CAROLINA | 89 | 73.16 | 146.02 | 6.73 |
| AGRAKANDA | 190 | 69.10 | 163.46 | 4.33 |
| ABBOTSLEIGH | 133 | 65.49 | 93.17 | 7.05 |
| HENFOLD | 172 | 60.89 | 80.60 | 5.94 |
| DICKOYA | 190 | 59.66 | 74.87 | 5.10 |
| VELLAIOYA | 130 | 56.69 | 77.94 | 5.85 |
| OUVAHKELLERT | 76 | 52.11 | 71.24 | 9.50 |
| STRATHDON | 117 | 47.58 | 68.06 | 4.58 |

Shannon and Waltrim were the most challenging Estates in the test period. The Shannon test MAE was particularly high, despite the relatively small sample of 20 records. This indicates that aggregate performance can hide important weaknesses in specific Estate/Grade groups.

## 9. Performance by Tea Grade and premium-grade analysis

### 9.1 Validation dataset

Among grades with at least 10 validation records, the largest reported errors included:

| Tea Grade | Records | MAE | RMSE | MAPE (%) | Actual mean price |
|---|---:|---:|---:|---:|---:|
| SILVER TIPS | 32 | 2,887.58 | 4,295.81 | 14.99 | 26,057.81 |
| FBOP SP | 10 | 420.57 | Not recorded | 18.09 | Not recorded |
| OP 1 | 42 | 342.06 | Not recorded | 25.72 | 1,370.55 |
| FBOP | 55 | 146.43 | Not recorded | Not recorded | Not recorded |
| FBOP 1 | 28 | 116.84 | Not recorded | Not recorded | Not recorded |
| PEKOE 1 | 52 | 116.53 | Not recorded | Not recorded | Not recorded |

Some premium grades had very small validation sample sizes:

| Tea Grade | Records | Actual mean price | Predicted mean price | MAE | MAPE (%) |
|---|---:|---:|---:|---:|---:|
| G SPECIAL | 5 | 13,800.00 | 12,224.09 | 3,909.62 | 40.48 |
| GOLDEN TIPS | 8 | 29,625.00 | 30,217.08 | 3,499.32 | 18.30 |
| SILVER TIPS | 32 | 26,057.81 | 26,220.25 | 2,887.58 | 14.99 |
| OP 1 | 42 | 1,370.55 | 1,378.26 | 342.06 | 25.72 |

The small sample sizes for G Special and Golden Tips mean that their metrics should be interpreted cautiously.

### 9.2 Test dataset

The test period showed substantial errors for several premium and unusual grades:

| Tea Grade | Records | MAE | RMSE | MAPE (%) |
|---|---:|---:|---:|---:|
| GOLDEN TIPS | 3 | 16,531.81 | 18,734.13 | 477.67 |
| G SPECIAL | 4 | 10,844.20 | 10,907.40 | 542.21 |
| SILVER TIPS | 24 | 4,673.41 | 7,672.45 | 98.33 |
| OP 1 | 35 | 282.66 | Not recorded | 22.32 |

Combined premium-grade test results (Golden Tips, G Special and Silver Tips, together with the reported premium-grade grouping) were:

| Records | MAE | RMSE | MAPE (%) |
|---:|---:|---:|---:|
| 66 | 3,257.99 | 6,681.64 | 102.17 |

The very high premium-grade MAPE is a significant limitation. The model should not be presented as equally reliable for standard grades and premium grades.

### 9.3 Large test prediction errors

Examples of the largest test errors included:

| Estate | Tea Grade | Actual price | Predicted price | Absolute error |
|---|---|---:|---:|---:|
| WALTRIM | SILVER TIPS | 1,380 | 26,507 | 25,127 |
| WALTRIM | GOLDEN TIPS | 2,000 | 26,848 | 24,848 |
| WALTRIM | GOLDEN TIPS | 11,500 | 31,914 | 20,414 |
| SHANNON | G SPECIAL | 2,000 | 14,775 | 12,775 |
| WALTRIM | SILVER TIPS | 33,000 | 20,354 | 12,646 |
| WALTRIM | SILVER TIPS | 15,000 | 27,565 | 12,565 |
| SHANNON | TEA FLOWER | 2,000 | 13,912 | 11,912 |
| SHANNON | SILVER TIPS | 8,500 | 19,026 | 10,526 |
| SHANNON | G SPECIAL | 2,000 | 12,499 | 10,499 |
| SHANNON | WHITE TEA | 3,000 | 13,139 | 10,139 |

These examples show that the model sometimes predicts values close to the historical premium-price range even when the actual test-period price is substantially lower.

## 10. Investigation of the test-period price distribution

The target distribution and selected Estate/Grade combinations were examined to understand the validation-to-test performance decline.

### Overall target distribution

| Dataset | Records | Mean | Median | Standard deviation | Minimum | Maximum |
|---|---:|---:|---:|---:|---:|---:|
| Training | 9,577 | 1,854.14 | 1,112.30 | 4,456.86 | 145.09 | 160,000 |
| Validation | 2,155 | 1,656.11 | 1,136.07 | 3,622.24 | 200.00 | 33,000 |
| Test | 1,868 | 1,427.57 | 1,104.46 | 2,773.02 | 237.29 | 33,000 |

### Selected Estate/Grade examples

| Estate / Grade | Dataset | Records | Mean price | Median price | Minimum | Maximum |
|---|---|---:|---:|---:|---:|---:|
| WALTRIM / SILVER TIPS | Training | 30 | 24,900 | 25,000 | 17,000 | 35,000 |
| WALTRIM / SILVER TIPS | Validation | 7 | 26,907.14 | 27,000 | 26,000 | 28,000 |
| WALTRIM / SILVER TIPS | Test | 17 | 23,606.67 | 26,333.33 | 1,380 | 33,000 |
| WALTRIM / GOLDEN TIPS | Training | 4 | 31,250 | 31,500 | 30,000 | 32,000 |
| WALTRIM / GOLDEN TIPS | Validation | 5 | 28,000 | 30,500 | 14,000 | 33,000 |
| WALTRIM / GOLDEN TIPS | Test | 3 | 15,500 | 11,500 | 2,000 | 33,000 |
| SHANNON / G SPECIAL | Training | 41 | 14,675.21 | 15,000 | 6,000 | 23,000 |
| SHANNON / G SPECIAL | Validation | 5 | 13,800 | 16,000 | 5,000 | 16,000 |
| SHANNON / G SPECIAL | Test | 4 | 2,000 | 2,000 | 2,000 | 2,000 |
| SHANNON / WHITE TEA | Training | 33 | 14,348.48 | 15,000 | 5,000 | 28,000 |
| SHANNON / WHITE TEA | Test | 4 | 3,233.33 | 3,000 | 3,000 | 3,933.33 |

The results indicate a notable difference in the observed prices for some premium Estate/Grade combinations between the earlier and later periods. For example, all four test observations for Shannon G Special had an actual price of 2,000, while the training and validation observations for that combination were substantially higher on average.

These findings suggest possible temporal distribution changes, unusual sale observations, or changes in the mix of products sold. They do not, by themselves, prove that the records are erroneous or that a permanent market-price change occurred. Original business records and operational context would be required to determine the cause.

The unusual values were not removed simply to improve model metrics. They should be reviewed with the relevant business stakeholders.

## 11. Historical baseline comparison

The tuned Random Forest was also compared against two simple historical-price approaches on the validation dataset.

| Method | Records | MAE | RMSE | MAPE (%) |
|---|---:|---:|---:|---:|
| Tuned Random Forest | 2,155 | **140.52** | **675.27** | **6.74** |
| Rolling Mean 3 | 2,155 | 149.91 | 737.65 | 7.01 |
| Previous Sale Price | 2,155 | 163.63 | 917.08 | 7.61 |

For the combined premium-grade validation subset (87 records):

| Method | MAE | RMSE | MAPE (%) |
|---|---:|---:|---:|
| Tuned Random Forest | **1,773.70** | **3,294.94** | **21.94** |
| Rolling Mean 3 | 1,974.58 | 3,618.50 | 23.58 |
| Previous Sale Price | 2,105.17 | 4,475.83 | 25.08 |

The Random Forest outperformed both simple historical baselines overall and on the combined premium-grade validation subset. However, the best individual baseline varied by grade: Previous Sale Price performed better for G Special and slightly better for Golden Tips, while Rolling Mean 3 was slightly better for Silver Tips. These individual groups had limited sample sizes, so a grade-specific hybrid was not introduced.

## 12. Model recommendation

### Recommended model: Tuned Random Forest Regressor

The tuned Random Forest is recommended as the selected model for the application prototype and a controlled pilot, subject to the limitations described below.

Reasons for selection:

1. **Strong validation accuracy:** It achieved the best tuned validation MAE (140.5234), RMSE (675.2723), MAPE (6.7364%) and R² (0.965246) among the tuned models.
2. **Cross-validation performance:** It achieved the lowest mean five-fold CV MAE (282.4541) among Random Forest, Extra Trees and Gradient Boosting.
3. **Historical baseline comparison:** It outperformed Previous Sale Price and Rolling Mean 3 on the overall validation dataset.
4. **Practical implementation:** A scikit-learn pipeline can package the preprocessing steps and estimator together, making inference and maintenance more straightforward.
5. **Non-linear relationships:** A tree ensemble can model non-linear relationships and interactions among Estate, Tea Grade, time and historical-price features without requiring a purely linear relationship.

### Important qualifications

- The final test MAE increased to 247.7042, test MAPE was 13.2749%, and test R² was 0.7334. The validation scores therefore overstate the performance achieved on the later test period.
- Performance was particularly weak for Shannon and Waltrim in the test period.
- Premium-grade test performance was poor: the reported combined premium-grade MAPE was 102.17%.
- Extra Trees had a lower fold-to-fold CV MAE standard deviation (48.88) than Random Forest (68.20). It was more consistent by this particular measure, although its mean CV MAE and validation metrics were worse.
- The current experiment does not establish that Random Forest is the best possible model across every Estate/Grade segment or every future period.

### Considerations for OLAX integration

| Consideration | Assessment |
|---|---|
| Predictive accuracy | Promising overall, but weaker on the later test period than validation. |
| Temporal consistency | Some degradation across time; monitoring and periodic evaluation are required. |
| Estate-level performance | Strong variation; Shannon and Waltrim require particular attention. |
| Grade-level performance | Standard grades are generally more predictable than several premium grades. |
| High-value observations | The model can smooth or lag sudden price changes; premium predictions need caution. |
| Interpretability | Feature importance and local error analysis can support investigation, but Random Forest is less directly interpretable than a linear model. |
| Maintenance | A packaged scikit-learn pipeline is practical to deploy and maintain, provided feature-generation logic is versioned and tested. |
| OLAX suitability | Suitable for a controlled prediction-support prototype, not as an unquestioned replacement for business judgement. |

## 13. Application safeguards and operational recommendations

1. Display the predicted Average Price as an estimate, not a guaranteed sale price.
2. Preserve the exact feature-generation logic used during training. In particular, calculate historical features using only information from dates earlier than the requested sale date.
3. Maintain access to historical actual sale prices so the application can calculate previous price, rolling means, days since previous sale, previous sale count and fallback level.
4. Do not expose `Sold Kilos` or `Sold Proceeds` as model inputs.
5. Flag predictions for combinations with limited historical support or poor observed validation/test performance. Shannon and Waltrim premium-grade combinations should receive particular attention.
6. Monitor prediction errors by Estate and Tea Grade as actual sale prices become available.
7. Review unusual premium-grade price movements with business stakeholders rather than automatically deleting those records.
8. Retrain or recalibrate only through a controlled process using newly available historical data and a fresh chronological evaluation. Do not use the existing test results as a tuning target.
9. Record the model version and prediction timestamp with each application prediction.

## 14. Final conclusion

The tuned Random Forest Regressor is the most suitable model among the evaluated candidates for proceeding to application development. It demonstrated the strongest tuned validation performance, the lowest mean cross-validation MAE among the tuned tree-based candidates, and better overall validation performance than the historical baselines.

However, the later test period revealed meaningful performance degradation, particularly for certain premium grades and Estates. The model should therefore be integrated as a decision-support tool for a controlled pilot, with clear prediction disclaimers, historical-feature consistency, segment-level monitoring and business review of unusual cases.

The recommendation is to **freeze the selected Random Forest configuration for the application prototype**, preserve the held-out test results as the current generalisation benchmark, and avoid claiming that the model is uniformly reliable across all Estates and Tea Grades.
