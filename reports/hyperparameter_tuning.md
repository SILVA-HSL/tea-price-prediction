# Hyperparameter Tuning

## 1. Objective

The objective of hyperparameter tuning was to improve the predictive performance of the regression models while maintaining a valid chronological evaluation strategy. The final test dataset was kept separate from model selection and hyperparameter tuning.

The target variable was **Average Price**. The input features consisted of the engineered numerical and categorical features prepared in Phase 2. `Sold Proceeds` and `Sold Kilos` were excluded from the model inputs.

## 2. Validation strategy

### Time-aware cross-validation

An expanding-window, five-fold time-series cross-validation strategy was used within the training dataset.

The folds were created using unique sale dates rather than randomly splitting individual records. Consequently, records belonging to the same sale date were kept together. For each fold, the model was trained on earlier dates and validated on the subsequent date period.

| Fold | Training records | Validation records | Training period | Validation period |
|---:|---:|---:|---|---|
| 1 | 1,665 | 1,352 | 2022-04-01 – 2022-11-08 | 2022-11-09 – 2023-05-30 |
| 2 | 3,017 | 1,583 | 2022-04-01 – 2023-05-30 | 2023-05-31 – 2023-12-07 |
| 3 | 4,600 | 1,720 | 2022-04-01 – 2023-12-07 | 2023-12-08 – 2024-06-28 |
| 4 | 6,320 | 1,727 | 2022-04-01 – 2024-06-28 | 2024-07-01 – 2024-12-26 |
| 5 | 8,047 | 1,530 | 2022-04-01 – 2024-12-26 | 2024-12-30 – 2025-06-23 |

This strategy reflects the chronological nature of tea sale data and avoids training on future observations when validating on earlier periods.

### Preprocessing within cross-validation

For the tuned models, preprocessing was included in each model pipeline. Numerical imputation and scaling, together with categorical imputation and one-hot encoding, were therefore fitted separately using the training portion of each fold.

This avoids allowing validation-fold information to influence preprocessing during cross-validation.

**Historical-feature assumption:** The engineered historical features follow a rolling one-step prediction scenario. A prediction for a sale date can use actual sale information from earlier dates, but not information from the same date or a future date. This assumption must also be followed by the deployed application.

## 3. Models selected for tuning

Randomized Search was performed for the following three tree-based models:

- Random Forest Regressor
- Extra Trees Regressor
- Gradient Boosting Regressor

For each model, 20 hyperparameter candidates were sampled and evaluated across the five time-aware folds, resulting in 100 candidate-fold fits per model.

The selection metric was **Mean Absolute Error (MAE)**. The search therefore selected the parameter combination with the lowest mean cross-validation MAE.

The initial model comparison also included Ridge Regression, XGBoost, LightGBM and an Artificial Neural Network (ANN). The available experiment record does not contain a completed hyperparameter-search result for each of those additional models. They are therefore not presented as having undergone the same tuning process.

## 4. Search results and selected hyperparameters

| Model | Search candidates | CV folds | Best mean CV MAE |
|---|---:|---:|---:|
| Random Forest | 20 | 5 | 282.4541 |
| Extra Trees | 20 | 5 | 288.4306 |
| Gradient Boosting | 20 | 5 | 283.6090 |

### 4.1 Random Forest

Selected hyperparameters:

| Parameter | Selected value |
|---|---:|
| `n_estimators` | 249 |
| `max_depth` | 15 |
| `max_features` | 0.7 |
| `min_samples_split` | 5 |
| `min_samples_leaf` | 1 |

Cross-validation MAE by fold:

| Fold | MAE |
|---:|---:|
| 1 | 381.34 |
| 2 | 257.05 |
| 3 | 275.79 |
| 4 | 321.70 |
| 5 | 176.39 |
| **Mean** | **282.45** |
| **Standard deviation** | **68.20** |

Search duration: approximately 586.89 seconds.

### 4.2 Extra Trees

Selected hyperparameters:

| Parameter | Selected value |
|---|---:|
| `n_estimators` | 249 |
| `max_depth` | 15 |
| `max_features` | 0.7 |
| `min_samples_split` | 5 |
| `min_samples_leaf` | 1 |

Cross-validation MAE by fold:

| Fold | MAE |
|---:|---:|
| 1 | 352.67 |
| 2 | 271.39 |
| 3 | 282.72 |
| 4 | 325.30 |
| 5 | 210.08 |
| **Mean** | **288.43** |
| **Standard deviation** | **48.88** |

Search duration: approximately 534.53 seconds.

### 4.3 Gradient Boosting

Selected hyperparameters:

| Parameter | Selected value |
|---|---:|
| `n_estimators` | 352 |
| `max_depth` | 2 |
| `learning_rate` | 0.0397275 |
| `min_samples_split` | 7 |
| `min_samples_leaf` | 1 |
| `subsample` | 0.8295835 |

Cross-validation MAE by fold:

| Fold | MAE |
|---:|---:|
| 1 | 371.50 |
| 2 | 277.66 |
| 3 | 263.12 |
| 4 | 322.81 |
| 5 | 182.95 |
| **Mean** | **283.61** |
| **Standard deviation** | **63.01** |

Search duration: approximately 42.83 seconds.

## 5. Tuned-model validation results

After selecting the best hyperparameters, each tuned model was evaluated on the separate validation dataset.

| Model | MAE | RMSE | MAPE (%) | R² |
|---|---:|---:|---:|---:|
| Random Forest | **140.5234** | **675.2723** | **6.7364** | **0.965246** |
| Extra Trees | 150.8346 | 703.8703 | 7.5259 | 0.962240 |
| Gradient Boosting | 159.8591 | 785.4288 | 9.2127 | 0.952983 |

### Improvement compared with initial configurations

| Model | Initial validation MAE | Tuned validation MAE | Change |
|---|---:|---:|---:|
| Random Forest | 144.03 | 140.52 | 2.43% improvement |
| Extra Trees | 154.77 | 150.83 | 2.54% improvement |
| Gradient Boosting | 143.28 | 159.86 | 11.58% deterioration |

The tuned Random Forest achieved the lowest validation MAE among the three tuned models. Gradient Boosting did not benefit from the selected search result on the validation dataset.

## 6. Test-set protection

The test dataset was not used to:

- Select hyperparameters.
- Choose between candidate configurations.
- Calculate cross-validation scores.
- Select the final model.

The Random Forest configuration was selected using training-set cross-validation and validation-set performance. Only after this selection was complete was the final Random Forest pipeline refitted using the combined training and validation data and evaluated on the held-out test dataset.

The test result is documented in the separate model evaluation document. It was not used to revise the selected hyperparameters.

## 7. ANN tuning status

An ANN model was included in the initial model comparison. Its validation performance was substantially weaker than the tree-based models:

| Model | Validation MAE | Validation RMSE | Validation MAPE (%) | Validation R² |
|---|---:|---:|---:|---:|
| ANN | 2,771.02 | 4,694.35 | 233.42 | -0.6796 |

The available experiment results do not show a systematic ANN hyperparameter search covering hidden-layer configurations, neuron counts, activation functions, dropout, learning rate, batch size and epochs. Accordingly, this report does not claim that those ANN tuning experiments were completed.

Given the substantial performance gap in the initial comparison and the strong results from the tuned tree-based models, the ANN was not selected for final deployment.

## 8. Tuning conclusion

Random Forest achieved the lowest mean cross-validation MAE (282.4541) among the three tuned models and the best validation MAE (140.5234). Extra Trees had the lowest cross-validation fold standard deviation (48.88), indicating more consistent fold-level MAE across the evaluated periods, but its validation MAE was higher than Random Forest.

The tuned Random Forest was therefore selected as the leading candidate for final evaluation. Its suitability was then assessed using the untouched test dataset and detailed Estate/Grade error analysis.
