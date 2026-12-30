
from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path
from typing import Optional

import math
import pandas as pd

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from app.services.feature_service import load_historical_data
from app.services.prediction_service import PredictionService


PROJECT_ROOT = Path(__file__).resolve().parents[1]

TEMPLATES_PATH = PROJECT_ROOT / "app" / "templates"
STATIC_PATH = PROJECT_ROOT / "app" / "static"


# Application services
historical_data: Optional[pd.DataFrame] = None
prediction_service: Optional[PredictionService] = None


@asynccontextmanager
async def lifespan(app: FastAPI):

    global historical_data, prediction_service

    # Load historical data once when the application starts
    historical_data = load_historical_data()

    # Initialize the trained prediction model
    prediction_service = PredictionService(
        historical_data=historical_data
    )

    print("Application initialized successfully.")
    print(f"Historical records loaded: {len(historical_data)}")
    print(
        f"Model: {prediction_service.model_name} "
        f"v{prediction_service.model_version}"
    )

    yield

    print("Application shutting down.")


app = FastAPI(
    title="Tea Average Price Prediction API",
    description="Predicts tea average sale prices using historical sales data.",
    version="1.0.0",
    lifespan=lifespan
)


# Static files and HTML templates
app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_PATH)),
    name="static"
)

templates = Jinja2Templates(directory=str(TEMPLATES_PATH))


# ---------------------------------------------------------
# REQUEST MODELS
# ---------------------------------------------------------

class PredictionRequest(BaseModel):

    expected_sale_date: date

    estate: str = Field(
        min_length=1,
        max_length=150
    )

    tea_grade: str = Field(
        min_length=1,
        max_length=150
    )


class ProceedsRequest(BaseModel):

    predicted_average_price: float = Field(gt=0)

    expected_sold_kilos: float = Field(gt=0)


# ---------------------------------------------------------
# FRONTEND
# ---------------------------------------------------------

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


# ---------------------------------------------------------
# APPLICATION OPTIONS
# ---------------------------------------------------------

@app.get("/api/options")
async def get_options():

    if historical_data is None:
        raise HTTPException(
            status_code=503,
            detail="Historical data is not available."
        )

    estates = sorted(
        historical_data["Estate"]
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
        .tolist()
    )

    grades = sorted(
        historical_data["Tea Grade"]
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
        .tolist()
    )

    return {
        "estates": estates,
        "tea_grades": grades
    }


# ---------------------------------------------------------
# PRICE PREDICTION
# ---------------------------------------------------------

@app.post("/api/predict")
async def predict_average_price(request: PredictionRequest):

    if prediction_service is None or historical_data is None:
        raise HTTPException(
            status_code=503,
            detail="Prediction service is not ready."
        )

    estate = request.estate.strip()
    tea_grade = request.tea_grade.strip()

    if not estate or not tea_grade:
        raise HTTPException(
            status_code=422,
            detail="Estate and Tea Grade are required."
        )

    # Validate selected Estate
    available_estates = set(
        historical_data["Estate"].astype(str).str.strip()
    )

    if estate not in available_estates:
        raise HTTPException(
            status_code=422,
            detail=f"Unknown Estate: {estate}"
        )

    # Validate selected Tea Grade
    available_grades = set(
        historical_data["Tea Grade"].astype(str).str.strip()
    )

    if tea_grade not in available_grades:
        raise HTTPException(
            status_code=422,
            detail=f"Unknown Tea Grade: {tea_grade}"
        )

    # Do not predict for dates before the historical dataset begins
    earliest_date = historical_data["Sale Date"].min().date()

    if request.expected_sale_date < earliest_date:
        raise HTTPException(
            status_code=422,
            detail=(
                "Expected Sale Date cannot be earlier than "
                f"the historical data start date ({earliest_date})."
            )
        )

    try:

        result = prediction_service.predict(
            expected_sale_date=request.expected_sale_date,
            estate=estate,
            tea_grade=tea_grade
        )

        return {
            "success": True,
            "predicted_average_price": round(
                result["predicted_average_price"], 2
            ),
            "model_name": result["model_name"],
            "model_version": result["model_version"],
            "target_column": result["target_column"],
            "prediction_assumption": result["prediction_assumption"],
            "historical_fallback_level": (
                result["input_features"]["Historical_Fallback_Level"]
            ),
            "message": "Average Price prediction generated successfully."
        }

    except ValueError as error:

        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    except Exception as error:

        print("Prediction error:", str(error))

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during prediction."
        )


# ---------------------------------------------------------
# ESTIMATED SALE PROCEEDS
# ---------------------------------------------------------

@app.post("/api/calculate-proceeds")
async def calculate_sale_proceeds(request: ProceedsRequest):

    predicted_price = request.predicted_average_price
    expected_kilos = request.expected_sold_kilos

    estimated_proceeds = predicted_price * expected_kilos

    if not math.isfinite(estimated_proceeds):
        raise HTTPException(
            status_code=422,
            detail="Unable to calculate estimated sale proceeds."
        )

    return {
        "success": True,
        "predicted_average_price": round(predicted_price, 2),
        "expected_sold_kilos": expected_kilos,
        "estimated_sale_proceeds": round(estimated_proceeds, 2),
        "message": "Estimated sale proceeds calculated successfully."
    }


# ---------------------------------------------------------
# HEALTH CHECK
# ---------------------------------------------------------

@app.get("/api/health")
async def health_check():

    return {
        "status": "healthy",
        "model_loaded": prediction_service is not None,
        "historical_data_loaded": historical_data is not None
    }
