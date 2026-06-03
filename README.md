# SaaS Business Analytics & Prediction Platform

A production-ready portfolio project built with Streamlit, Supabase, PostgreSQL, and Python ML modules.

## Features
- Supabase authentication for login/register
- Streamlit dashboard with dark SaaS UI
- Total users, active customers, subscription analytics, MRR/ARR, revenue growth, churn rate, retention
- Customer analytics, revenue analytics, churn prediction, and reports pages
- CSV upload and Plotly interactive charts
- AI generated business insights (OpenAI optional)
- PDF report export
- Customer churn prediction with Random Forest
- Revenue forecasting with Linear Regression
- Customer segmentation with KMeans

## Folder structure
- `streamlit_app.py` - main Streamlit entrypoint
- `src/` - application modules and ML pipelines
- `schemas/schema.sql` - PostgreSQL table definitions and sample seeds
- `requirements.txt` - Python dependencies
- `.env.example` - environment variables template

## Setup
1. Create a Python virtual environment and activate it.
2. Install dependencies:
```bash
pip install -r requirements.txt
```
3. Copy `.env.example` to `.env` and add your Supabase project values.
4. Provision a Supabase PostgreSQL database and deploy the schema in `schemas/schema.sql`.
5. Run the app:
```bash
streamlit run streamlit_app.py
```

## Environment variables
- `SUPABASE_URL`
- `SUPABASE_KEY`
- `OPENAI_API_KEY` (optional for AI insights)

## Notes
- The platform uses modular ML pipelines for training and predictions.
- The Supabase client centralizes auth and data queries.
- Chart components are optimized for dark dashboard styling.
