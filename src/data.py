import pandas as pd
from datetime import datetime


class DataRepository:
    def __init__(self, client):
        self.client = client

    def fetch_table(self, table_name: str, limit: int = 1000) -> pd.DataFrame:
        response = self.client.table(table_name).select("*").limit(limit).execute()
        data = response.data or []
        return pd.DataFrame(data)

    def get_total_users(self) -> int:
        return len(self.fetch_table("users"))

    def get_active_customers(self) -> int:
        df = self.fetch_table("customers")
        if "status" in df.columns:
            return int(df[df["status"] == "active"].shape[0])
        return int(df.shape[0])

    def get_subscription_summary(self) -> dict:
        df = self.fetch_table("subscriptions")
        if df.empty:
            return {"active_plans": 0, "mrr": 0.0, "arr": 0.0, "customer_count": 0}

        df["monthly_amount"] = pd.to_numeric(df.get("monthly_amount", 0), errors="coerce").fillna(0.0)
        df["annual_amount"] = pd.to_numeric(df.get("annual_amount", 0), errors="coerce").fillna(0.0)
        mrr = df["monthly_amount"].sum()
        arr = df["annual_amount"].sum() or mrr * 12
        return {
            "active_plans": int(df["status"].eq("active").sum()) if "status" in df.columns else int(df.shape[0]),
            "mrr": round(mrr, 2),
            "arr": round(arr, 2),
            "customer_count": int(df["customer_id"].nunique()) if "customer_id" in df.columns else int(df.shape[0]),
        }

    def get_revenue_timeseries(self) -> pd.DataFrame:
        df = self.fetch_table("revenue", limit=2000)
        if df.empty:
            return pd.DataFrame(columns=["recorded_at", "amount"])

        df["recorded_at"] = pd.to_datetime(df.get("recorded_at", df.get("date")), errors="coerce")
        df["amount"] = pd.to_numeric(df.get("amount", 0), errors="coerce").fillna(0.0)
        return df.sort_values(by="recorded_at").reset_index(drop=True)

    def get_revenue_growth(self) -> dict:
        df = self.get_revenue_timeseries()
        if df.empty or df.shape[0] < 2:
            return {"growth_pct": 0.0, "last_amount": 0.0, "previous_amount": 0.0}

        latest = float(df.iloc[-1]["amount"])
        previous = float(df.iloc[-2]["amount"])
        change = latest - previous
        pct = round((change / previous * 100) if previous else 0.0, 2)
        return {"growth_pct": pct, "last_amount": latest, "previous_amount": previous}

    def get_churn_rate(self) -> float:
        df = self.fetch_table("customers")
        if df.empty or "status" not in df.columns:
            return 0.0
        total = df.shape[0]
        churned = int(df[df["status"] == "churned"].shape[0])
        return round((churned / total * 100) if total else 0.0, 2)

    def get_retention_rate(self) -> float:
        df = self.fetch_table("customers")
        if df.empty or "status" not in df.columns:
            return 0.0
        retained = int(df[df["status"] == "active"].shape[0])
        total = df.shape[0]
        return round((retained / total * 100) if total else 0.0, 2)

    def get_subscription_breakdown(self) -> pd.DataFrame:
        df = self.fetch_table("subscriptions")
        if df.empty or "plan_name" not in df.columns:
            return pd.DataFrame()
        return df.groupby("plan_name")["customer_id"].nunique().reset_index(name="customers").sort_values(by="customers", ascending=False)

    def get_customer_segments(self) -> pd.DataFrame:
        return self.fetch_table("customers")

    def load_uploaded_csv(self, uploaded_file) -> pd.DataFrame:
        return pd.read_csv(uploaded_file)

    def get_predictions(self) -> pd.DataFrame:
        return self.fetch_table("predictions")

    def insert_record(self, table_name: str, payload: dict) -> dict:
        if not payload:
            return {"error": "Payload is empty."}

        response = self.client.table(table_name).insert(payload).execute()
        error = getattr(response, "error", None)
        if error:
            message = getattr(error, "message", str(error))
            return {"error": message}
        return {"data": response.data}

    def insert_records(self, table_name: str, records: list[dict]) -> dict:
        if not records:
            return {"error": "No records to insert."}

        response = self.client.table(table_name).insert(records).execute()
        error = getattr(response, "error", None)
        if error:
            message = getattr(error, "message", str(error))
            return {"error": message}
        return {"data": response.data}

    def upload_dataframe(self, table_name: str, df: pd.DataFrame) -> dict:
        if df.empty:
            return {"error": "Uploaded dataframe is empty."}
        records = df.where(pd.notnull(df), None).to_dict(orient="records")
        return self.insert_records(table_name, records)
