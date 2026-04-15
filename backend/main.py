"""
====================================================================
TASK 6 — FastAPI Inference Service (backend/main.py)
====================================================================
Run with: uvicorn main:app --reload --port 8001
"""

import os
import warnings
from contextlib import asynccontextmanager
from datetime import datetime
from typing import List

import joblib
import pandas as pd
import numpy as np
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

warnings.filterwarnings("ignore")

# -----------------------------------------------------------------
# Module-level model store
# -----------------------------------------------------------------
MODEL: dict = {}

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")
DATA_PATH  = os.path.join(BASE_DIR, "..", "price_data.csv")

# -----------------------------------------------------------------
# Lifespan — load / unload model
# -----------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    if os.path.exists(MODEL_PATH):
        payload = joblib.load(MODEL_PATH)
        MODEL.update(payload)
        print(f"✅ XGBoost model loaded. Last training date: {MODEL.get('last_date')}")
    else:
        print("⚠️  model.pkl not found — run export_model.py first!")
    yield
    # Shutdown
    MODEL.clear()
    print("🔒 Model unloaded.")

# -----------------------------------------------------------------
# FastAPI app
# -----------------------------------------------------------------
app = FastAPI(
    title="Way2Agribusiness Price Forecasting API",
    description="XGBoost-based crop price prediction microservice.",
    version="1.1.0",
    lifespan=lifespan,
)

# CORS — allow Django frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------------------------------------------
# Pydantic schemas
# -----------------------------------------------------------------
class ForecastItem(BaseModel):
    date: str
    price: float

class ForecastResponse(BaseModel):
    forecast: List[ForecastItem]
    generated_at: str

# -----------------------------------------------------------------
# Endpoints
# -----------------------------------------------------------------
@app.get("/", summary="Health check")
def health():
    return {"status": "ok", "service": "Way2Agribusiness Price Forecasting API"}


@app.get("/predict", response_model=ForecastResponse, summary="XGBoost price forecast")
def predict(months: int = Query(default=12, ge=1, le=60, description="Months to forecast")):
    if "model" not in MODEL:
        raise HTTPException(
            status_code=503,
            detail="Model not loaded. Run export_model.py first and restart the server.",
        )

    model        = MODEL["model"]
    feature_cols = MODEL["feature_cols"]
    last_date    = pd.to_datetime(MODEL["last_date"])
    
    # We'll work with a temporary dataframe to compute lags iteratively
    recent_data = MODEL["last_data"].copy()
    recent_data['date'] = pd.to_datetime(recent_data['date'])
    
    forecast_results = []
    current_date = last_date

    for _ in range(months):
        current_date = current_date + pd.DateOffset(months=1)
        
        # Build features for the next month
        # Note: In a production setting, this should strictly match the export_model logic
        row = {
            'date':    current_date,
            'year':    current_date.year,
            'month':   current_date.month,
            'quarter': current_date.quarter,
        }
        
        # Add lags
        for lag in [1, 2, 3, 6, 12]:
            if len(recent_data) >= lag:
                row[f'price_lag_{lag}'] = recent_data['price_final'].iloc[-lag]
            else:
                row[f'price_lag_{lag}'] = recent_data['price_final'].mean()

        # Add rolling mean
        for window in [3, 6, 12]:
            if len(recent_data) >= window:
                row[f'price_rolling_mean_{window}'] = recent_data['price_final'].tail(window).mean()
            else:
                row[f'price_rolling_mean_{window}'] = recent_data['price_final'].mean()
        
        # Add seasonality
        row['month_sin'] = np.sin(2 * np.pi * row['month'] / 12)
        row['month_cos'] = np.cos(2 * np.pi * row['month'] / 12)
        
        # Predict
        feat_df = pd.DataFrame([row])[feature_cols]
        pred_price = float(model.predict(feat_df)[0])
        
        # Append to recent_data so it can be used for next month's lags
        row['price_final'] = pred_price
        recent_data = pd.concat([recent_data, pd.DataFrame([row])], ignore_index=True)
        
        forecast_results.append(ForecastItem(date=str(current_date.date()), price=round(pred_price, 2)))

    return ForecastResponse(
        forecast=forecast_results,
        generated_at=datetime.utcnow().isoformat() + "Z",
    )


@app.get("/history", summary="Historical price data")
def history():
    if not os.path.exists(DATA_PATH):
        raise HTTPException(status_code=404, detail="price_data.csv not found.")

    df = pd.read_csv(DATA_PATH, parse_dates=["date"])
    df = df.sort_values("date")
    # Simple interpolation for missing values
    df["avg_monthly_price"] = df["avg_monthly_price"].interpolate(method="linear")

    rows = [
        {"date": str(row["date"].date()), "price": round(float(row["avg_monthly_price"]), 2)}
        for _, row in df.iterrows()
    ]
    return {"history": rows}
