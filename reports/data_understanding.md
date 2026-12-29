# Phase 1 – Data Understanding and Initial Analysis

## 1. Dataset Overview

The dataset contains historical tea sales records with the following columns:

- Sale Year/Month
- Sale Date
- Estate
- Tea Grade
- Sold Kilos
- Sold Proceeds
- Average Price

**Dataset summary:**

| Description | Result |
|---|---:|
| Total records | 13,600 |
| Total columns | 7 |
| Unique estates | 12 |
| Unique tea grades | 59 |
| Date range | 2022-04-01 to 2026-09-02 |
| Months covered | 54 |

The original dataset is confidential and is maintained locally. Raw records are not included in the project repository or shared externally.

## 2. Data Quality Assessment

The following checks were performed:

| Check | Finding |
|---|---|
| Missing values | 0 |
| Exact duplicate records | 0 |
| Duplicate Estate–Date–Grade combinations | 0 |
| Invalid sale dates | 0 |
| Blank Estate values | 0 |
| Blank Tea Grade values | 0 |
| Sold Kilos less than or equal to zero | 0 |
| Sold Proceeds less than or equal to zero | 0 |
| Average Price less than or equal to zero | 0 |
| Sale Year/Month inconsistencies | 0 |

**Conclusion:** No missing values, duplicate records, or invalid values were identified during the initial validation.

## 3. Numerical Data Analysis

| Metric | Sold Kilos | Average Price |
|---|---:|---:|
| Mean | 2,470.43 | 1,764.17 |
| Median | 1,163.50 | 1,116.09 |
| Minimum | 0.50 | 145.09 |
| Maximum | 68,695 | 160,000 |

Average Price has a highly positively skewed distribution, with a skewness value of approximately **9.53**. This indicates that a relatively small number of records have substantially higher prices than the majority.

## 4. Outlier Analysis

The Interquartile Range (IQR) method was used for an initial outlier assessment of Average Price.

- Lower bound: 364.41
- Upper bound: 1,849.88
- Potential outliers: 838 records
- Percentage of potential outliers: 6.16%

Further analysis by Tea Grade showed that several premium grades, including GOLDEN TIPS, SILVER TIPS, Blooming Shannon, and White Tea, naturally have considerably higher prices.

**Decision:** Potential outliers will not be automatically removed. These values may represent genuine premium tea sales and should be retained unless further business validation identifies errors.

## 5. Estate and Tea Grade Analysis

- The dataset contains 12 unique estates and 59 unique tea grades.
- There are 184 unique Estate–Tea Grade combinations.
- 70 combinations (38.04%) contain fewer than 10 records.

This indicates that some Estate–Tea Grade combinations have limited historical data. The modelling approach should consider this when generating historical features and handling combinations with insufficient history.

## 6. Temporal Analysis

The dataset covers 54 months of historical sales records.

Monthly record counts show variation across the observed period:

- Minimum monthly records: 47
- Maximum monthly records: 350
- Average monthly records: approximately 252

Sale Date will be used to derive relevant time-based features, such as year, month, and quarter.

## 7. Initial Machine Learning Decisions

Based on the findings, the following decisions have been made:

1. **Prediction target:** Average Price.
2. **Date information:** Sale Date will be used to derive temporal features.
3. **Categorical features:** Estate and Tea Grade will be included as categorical predictors.
4. **Sold Proceeds:** Excluded from model inputs because it is directly related to Average Price and Sold Kilos.
5. **Sold Kilos:** Excluded from model inputs based on the agreed prediction interface requirements.
6. **Outliers:** Retained for further modelling and evaluation rather than automatically removed.
7. **Missing values and duplicates:** No treatment is currently required because none were identified.
8. **Data splitting:** A chronological train, validation, and test split will be used to avoid future-data leakage.

## 8. Conclusion

The initial analysis confirms that the dataset is complete and contains no identified duplicate or invalid records. However, Average Price has a highly skewed distribution, and price differences across tea grades need to be considered during model development.

The next phase will focus on feature engineering, including temporal features and historical price information, while ensuring that only information available before the prediction date is used.

