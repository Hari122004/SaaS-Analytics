import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report


def train_churn_model(customers: pd.DataFrame) -> dict:
    if customers.empty:
        return {"error": "Customer dataset is empty."}

    df = customers.copy()
    if "status" not in df.columns:
        return {"error": "Customer dataset must include a status column."}

    df = df[df["status"].isin(["active", "churned"])].copy()
    df["target"] = df["status"].apply(lambda value: 1 if value == "churned" else 0)
    numeric_cols = [
        c
        for c in ["monthly_amount", "annual_amount", "total_spent", "tenure_months", "engagement_score"]
        if c in df.columns
    ]
    if not numeric_cols:
        return {"error": "No numeric feature columns were found for churn modeling."}

    df[numeric_cols] = df[numeric_cols].apply(pd.to_numeric, errors="coerce").fillna(0.0)
    features = pd.get_dummies(df[numeric_cols + ["plan_name"]].fillna("unknown")) if "plan_name" in df.columns else df[numeric_cols]

    X = features
    y = df["target"]
    if X.empty or y.empty:
        return {"error": "Failed to build training data."}

    # Attempt to stratify split; if dataset is too small for stratification, fall back to a plain split
    try:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
    except ValueError:
        # Not enough members per class to stratify; do a regular split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

    # If after splitting we still don't have at least two classes in training, abort with helpful message
    if y_train.nunique() < 2:
        counts = y.value_counts().to_dict()
        return {
            "error": (
                "Not enough labeled examples to train churn model. "
                f"Class distribution: {counts}. Need at least 2 examples of each class."
            )
        }

    model = RandomForestClassifier(n_estimators=120, random_state=42)
    try:
        model.fit(X_train, y_train)
    except Exception as e:
        return {"error": f"Model training failed: {str(e)}"}

    y_pred = model.predict(X_test)
    report = classification_report(y_test, y_pred, output_dict=True)

    # If model supports predict_proba, compute average churn probability; otherwise skip
    churn_probability = None
    if hasattr(model, "predict_proba"):
        try:
            churn_probability = float(model.predict_proba(X_test)[:, 1].mean())
        except Exception:
            churn_probability = None

    return {
        "model": model,
        "features": X.columns.tolist(),
        "accuracy": round(accuracy_score(y_test, y_pred) * 100, 2),
        "churn_probability": round(churn_probability * 100, 2),
        "report": report,
    }


def predict_churn(model, customer_records: pd.DataFrame) -> pd.DataFrame:
    if customer_records.empty:
        return customer_records

    numeric_cols = [
        c
        for c in ["monthly_amount", "annual_amount", "total_spent", "tenure_months", "engagement_score"]
        if c in customer_records.columns
    ]
    customer_records[numeric_cols] = customer_records[numeric_cols].apply(pd.to_numeric, errors="coerce").fillna(0.0)
    features = pd.get_dummies(customer_records[numeric_cols + ["plan_name"]].fillna("unknown")) if "plan_name" in customer_records.columns else customer_records[numeric_cols]
    predictions = model.predict_proba(features)[:, 1]
    customer_records["churn_probability"] = predictions
    return customer_records
