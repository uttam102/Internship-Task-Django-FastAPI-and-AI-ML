"""
====================================================================
TASK 7 — Django Views (frontend/forecasting/views.py)
====================================================================
"""

import httpx
from django.shortcuts import render
from django.conf import settings


def dashboard(request):
    api = settings.FASTAPI_BASE_URL

    history_dates = []
    history_prices = []
    forecast_dates = []
    forecast_prices = []
    error_msg = None

    try:
        # Fetch historical data
        hist_resp = httpx.get(f"{api}/history", timeout=10)
        hist_resp.raise_for_status()
        for row in hist_resp.json().get("history", []):
            history_dates.append(row["date"][:7])
            history_prices.append(row["price"])

        # Fetch 12-month forecast
        pred_resp = httpx.get(f"{api}/predict?months=12", timeout=10)
        pred_resp.raise_for_status()
        for item in pred_resp.json().get("forecast", []):
            forecast_dates.append(item["date"][:7])
            forecast_prices.append(item["price"])

    except Exception as exc:
        error_msg = (
            f"⚠️ Could not reach the FastAPI inference service at {api}. "
            f"Please make sure it is running on port 8001. Details: {exc}"
        )

    context = {
        "history_dates": history_dates,
        "history_prices": history_prices,
        "forecast_dates": forecast_dates,
        "forecast_prices": forecast_prices,
        "error_msg": error_msg,
    }
    return render(request, "forecasting/dashboard.html", context)
