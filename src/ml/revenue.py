import pandas as pd
from sklearn.linear_model import LinearRegression


def train_revenue_forecast(revenue: pd.DataFrame, forecast_periods: int = 6) -> dict:
    if revenue.empty:
        return {"error": "Revenue dataset is empty."}

    df = revenue.copy()
    df["recorded_at"] = pd.to_datetime(df.get("recorded_at", df.get("date")), errors="coerce")
    df["amount"] = pd.to_numeric(df.get("amount", 0), errors="coerce").fillna(0.0)
    df = df.dropna(subset=["recorded_at"]).sort_values("recorded_at")
    if df.shape[0] < 3:
        return {"error": "At least three revenue records are required for forecasting."}

    df["month_index"] = range(len(df))
    X = df[["month_index"]]
    y = df["amount"]
    model = LinearRegression()
    model.fit(X, y)

    future_index = list(range(len(df), len(df) + forecast_periods))
    forecast_values = model.predict(pd.DataFrame({"month_index": future_index}))
    forecast_df = pd.DataFrame(
        {
            "recorded_at": pd.date_range(start=df["recorded_at"].iloc[-1] + pd.offsets.MonthBegin(1), periods=forecast_periods, freq="MS"),
            "forecast_amount": forecast_values,
        }
    )

    return {
        "model": model,
        "history": df[["recorded_at", "amount"]],
        "forecast": forecast_df,
        "trend_slope": float(model.coef_[0]),
    }
