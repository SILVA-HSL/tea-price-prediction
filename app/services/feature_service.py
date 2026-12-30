
from pathlib import Path

import numpy as np
import pandas as pd


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Update this filename if your actual source file has a different name.
DATA_PATH = PROJECT_ROOT / "data" / "raw" / "sale_data.xlsx"


# Exact feature order used during model training
INPUT_FEATURES = [
    "Year",
    "Month",
    "Quarter",
    "DayOfYear",
    "Month_Sin",
    "Month_Cos",
    "Previous_Sale_Price",
    "Rolling_Mean_3",
    "Rolling_Mean_6",
    "Days_Since_Previous_Sale",
    "Previous_Sale_Count",
    "Has_Previous_Sale",
    "Estate",
    "Tea Grade",
    "Historical_Fallback_Level"
]


def load_historical_data():
    """
    Load historical tea sales data from the local Excel file.
    """

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Historical dataset not found: {DATA_PATH}"
        )

    df = pd.read_excel(DATA_PATH)

    required_columns = [
        "Sale Date",
        "Estate",
        "Tea Grade",
        "Average Price"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required dataset columns: {missing_columns}"
        )

    df["Sale Date"] = pd.to_datetime(
        df["Sale Date"],
        errors="coerce"
    )

    df["Average Price"] = pd.to_numeric(
        df["Average Price"],
        errors="coerce"
    )

    df["Estate"] = df["Estate"].astype("string").str.strip()
    df["Tea Grade"] = df["Tea Grade"].astype("string").str.strip()

    df = df.dropna(
        subset=[
            "Sale Date",
            "Estate",
            "Tea Grade",
            "Average Price"
        ]
    )

    df = df.sort_values(
        by=["Sale Date", "Estate", "Tea Grade"]
    ).reset_index(drop=True)

    return df


def build_prediction_features(
    expected_sale_date,
    estate,
    tea_grade,
    historical_df
):
    """
    Generate the 15 model features for a single prediction.

    Only historical sales strictly before the expected sale
    date are considered.
    """

    expected_sale_date = pd.Timestamp(expected_sale_date)

    estate = str(estate).strip()
    tea_grade = str(tea_grade).strip()

    if not estate or not tea_grade:
        raise ValueError("Estate and Tea Grade are required.")

    # --------------------------------------------------
    # 1. Filter historical records
    # --------------------------------------------------

    # Strictly earlier dates only.
    history = historical_df[
        historical_df["Sale Date"] < expected_sale_date
    ].copy()

    history = history.sort_values("Sale Date")

    # --------------------------------------------------
    # 2. Temporal features
    # --------------------------------------------------

    year = expected_sale_date.year
    month = expected_sale_date.month

    features = {
        "Year": year,
        "Month": month,
        "Quarter": expected_sale_date.quarter,
        "DayOfYear": expected_sale_date.dayofyear,
        "Month_Sin": np.sin(2 * np.pi * month / 12),
        "Month_Cos": np.cos(2 * np.pi * month / 12)
    }

    # --------------------------------------------------
    # 3. Estate and Grade historical records
    # --------------------------------------------------

    group_history = history[
        (history["Estate"] == estate)
        & (history["Tea Grade"] == tea_grade)
    ].sort_values("Sale Date")

    grade_history = history[
        history["Tea Grade"] == tea_grade
    ]

    estate_history = history[
        history["Estate"] == estate
    ]

    previous_sale_count = len(group_history)

    # --------------------------------------------------
    # 4. Previous sale price and rolling averages
    # --------------------------------------------------

    if previous_sale_count > 0:

        previous_sale_price = float(
            group_history["Average Price"].iloc[-1]
        )

        rolling_mean_3 = float(
            group_history["Average Price"]
            .tail(3)
            .mean()
        )

        rolling_mean_6 = float(
            group_history["Average Price"]
            .tail(6)
            .mean()
        )

        previous_sale_date = group_history[
            "Sale Date"
        ].iloc[-1]

        days_since_previous_sale = (
            expected_sale_date - previous_sale_date
        ).days

        has_previous_sale = 1

        fallback_level = "Estate-Grade History"

    else:

        # No previous sale for this Estate-Grade combination.
        previous_sale_price = np.nan
        rolling_mean_3 = np.nan
        rolling_mean_6 = np.nan

        days_since_previous_sale = np.nan
        has_previous_sale = 0

        # --------------------------------------------------
        # 5. Historical fallback calculation
        # --------------------------------------------------

        if not grade_history.empty:

            fallback_price = float(
                grade_history["Average Price"].mean()
            )

            fallback_level = "Grade History"

        elif not estate_history.empty:

            fallback_price = float(
                estate_history["Average Price"].mean()
            )

            fallback_level = "Estate History"

        elif not history.empty:

            fallback_price = float(
                history["Average Price"].mean()
            )

            fallback_level = "Overall History"

        else:

            fallback_price = np.nan

            fallback_level = (
                "No Historical Information"
            )

        previous_sale_price = fallback_price
        rolling_mean_3 = fallback_price
        rolling_mean_6 = fallback_price

    # --------------------------------------------------
    # 6. Add historical features
    # --------------------------------------------------

    features.update({
        "Previous_Sale_Price": previous_sale_price,
        "Rolling_Mean_3": rolling_mean_3,
        "Rolling_Mean_6": rolling_mean_6,
        "Days_Since_Previous_Sale": days_since_previous_sale,
        "Previous_Sale_Count": previous_sale_count,
        "Has_Previous_Sale": has_previous_sale,
        "Estate": estate,
        "Tea Grade": tea_grade,
        "Historical_Fallback_Level": fallback_level
    })

    # --------------------------------------------------
    # 7. Create model input DataFrame
    # --------------------------------------------------

    feature_df = pd.DataFrame(
        [features],
        columns=INPUT_FEATURES
    )

    return feature_df
