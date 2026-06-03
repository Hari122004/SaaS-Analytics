import pandas as pd
from sklearn.cluster import KMeans


def segment_customers(customers: pd.DataFrame, n_clusters: int = 4) -> dict:
    if customers.empty:
        return {"error": "Customer dataset is empty."}

    df = customers.copy()
    numeric_cols = [
        c
        for c in ["monthly_amount", "annual_amount", "total_spent", "tenure_months", "engagement_score"]
        if c in df.columns
    ]
    if len(numeric_cols) < 2:
        return {"error": "At least two numeric fields are required for segmentation."}

    df[numeric_cols] = df[numeric_cols].apply(pd.to_numeric, errors="coerce").fillna(0.0)
    kmeans = KMeans(n_clusters=min(n_clusters, len(df)), random_state=42)
    df["segment"] = kmeans.fit_predict(df[numeric_cols])

    summary = df.groupby("segment")[numeric_cols].mean().round(2).reset_index()
    return {
        "segments": df,
        "summary": summary,
        "centroids": kmeans.cluster_centers_.tolist(),
    }
