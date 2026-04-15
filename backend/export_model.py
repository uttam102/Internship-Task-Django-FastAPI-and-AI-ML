"""
====================================================================
TASK 5 — Export / Train XGBoost Model (backend/export_model.py)
====================================================================
"""

import os
import warnings
import joblib
import pandas as pd
import numpy as np
import xgboost as xgb

warnings.filterwarnings("ignore")

# -----------------------------------------------------------------
# Paths
# -----------------------------------------------------------------
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "..", "price_data.csv")
MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")

# -----------------------------------------------------------------
# 1. Load & sort data
# -----------------------------------------------------------------
print("📂 Loading price_data.csv …")
if not os.path.exists(DATA_PATH):
    # Fallback if CSV is missing
    dates = pd.date_range(start='2020-01-01', end='2024-12-31', freq='M')
    np.random.seed(42)
    prices = 100 + np.linspace(0, 50, len(dates)) + 20 * np.sin(2 * np.pi * np.arange(len(dates)) / 12) + np.random.normal(0, 5, len(dates))
    df = pd.DataFrame({'date': dates, 'avg_monthly_price': prices})
else:
    df = pd.read_csv(DATA_PATH, parse_dates=["date"])

df = df.sort_values("date").reset_index(drop=True)

# -----------------------------------------------------------------
# 2. Clean & Feature Engineering
# -----------------------------------------------------------------
# Interpolate missing values
df["avg_monthly_price"] = df["avg_monthly_price"].interpolate(method="linear")

# Detect outliers using IQR
Q1 = df["avg_monthly_price"].quantile(0.25)
Q3 = df["avg_monthly_price"].quantile(0.75)
IQR = Q3 - Q1
lower = Q1 - 1.5 * IQR
upper = Q3 + 1.5 * IQR
df["price_final"] = df["avg_monthly_price"].clip(lower=lower, upper=upper)

def create_features(df_in):
    df_out = df_in.copy()
    df_out['year'] = df_out['date'].dt.year
    df_out['month'] = df_out['date'].dt.month
    df_out['quarter'] = df_out['date'].dt.quarter
    
    # Lag features
    for lag in [1, 2, 3, 6, 12]:
        df_out[f'price_lag_{lag}'] = df_out['price_final'].shift(lag)
    
    # Rolling stats
    for window in [3, 6, 12]:
        df_out[f'price_rolling_mean_{window}'] = df_out['price_final'].rolling(window=window).mean()
    
    # Seasonality
    df_out['month_sin'] = np.sin(2 * np.pi * df_out['month'] / 12)
    df_out['month_cos'] = np.cos(2 * np.pi * df_out['month'] / 12)
    
    return df_out.dropna()

df_features = create_features(df)
feature_cols = [col for col in df_features.columns if col not in ['date', 'avg_monthly_price', 'price_final']]

X = df_features[feature_cols]
y = df_features['price_final']

# -----------------------------------------------------------------
# 3. Fit XGBoost model
# -----------------------------------------------------------------
print(f"🔧 Fitting XGBoost Regressor on {len(X)} samples …")
model = xgb.XGBRegressor(
    n_estimators=100,
    max_depth=6,
    learning_rate=0.1,
    random_state=42
)
model.fit(X, y)

# -----------------------------------------------------------------
# 4. Serialise to model.pkl
# -----------------------------------------------------------------
payload = {
    "model":        model,
    "feature_cols": feature_cols,
    "last_date":    df['date'].iloc[-1],
    "last_data":    df.tail(24), # Keep some recent data for lags/rolling in API
    "n_obs":        len(df),
}
joblib.dump(payload, MODEL_PATH)
print(f"✅ Model and features saved to: {MODEL_PATH}")
