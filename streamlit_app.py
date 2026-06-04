import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from src.config import settings
from src.supabase_client import SupabaseClient
from src.ui import (
    render_dashboard,
    render_customer_analytics,
    render_revenue_analytics,
    render_churn_prediction,
    render_reports,
)

# Clear Streamlit cache at startup
if "app_initialized" not in st.session_state:
    st.cache_data.clear()
    st.cache_resource.clear()
    st.session_state["app_initialized"] = True


PAGE_OPTIONS = [
    "Dashboard",
    "Customer Analytics",
    "Revenue Analytics",
    "Churn Prediction",
    "Reports",
]


def apply_theme():
    st.set_page_config(
        page_title="SaaS Analytics AI Platform",
        layout="wide",
    )
    st.markdown(
        """
        <style>
            * {color: #e6edf3;}
            body {background-color:#0e1117; color:#e6edf3;}
            section.main {background-color:#0e1117; color:#e6edf3;}
            header, .stApp, .css-1outpf7, .css-ffhzg2 {background-color:#0e1117; color:#e6edf3;}
            h1, h2, h3, h4, h5, h6, p, span, div, label {color: #e6edf3 !important;}
            .stMarkdown, .stMetric {color: #e6edf3 !important;}
            .stMetricLabel {color: #a8b3c1 !important;}
            .stMetricValue {color: #ffffff !important;}
            .stTabs [data-baseweb="tab-list"] button {color: #a8b3c1 !important;}
            .stTabs [data-baseweb="tab-list"] button[aria-selected="true"] {color: #ff6b6b !important;}
            .element-container:has(> .topbar) {
                margin: 0 !important;
                padding: 0 !important;
                width: 100vw;
                position: relative;
                left: 50%;
                right: 50%;
                margin-left: -50vw !important;
                margin-right: -50vw !important;
            }
            .topbar {
                background: linear-gradient(90deg, #0c234b, #1f4ea1, #4f7bff);
                border-radius: 0 0 26px 26px;
                padding: 28px 40px;
                margin-bottom: 28px;
                box-shadow: 0 12px 40px rgba(0,0,0,0.3);
                width: 100%;
                box-sizing: border-box;
            }
            .topbar .brand {
                color: #ffffff !important;
                font-size: 32px;
                font-weight: 700;
                margin-bottom: 6px;
                letter-spacing: -0.5px;
            }
            .topbar .nav-text {
                color: rgba(255,255,255,0.85) !important;
                font-size: 15px;
                margin-top: 4px;
                line-height: 1.4;
            }
            .logo-button {
                background: rgba(255,255,255,0.1);
                border: 1px solid rgba(255,255,255,0.3);
                border-radius: 999px;
                color: #ffffff;
                font-weight: 600;
                padding: 14px 28px;
                cursor: pointer;
                font-size: 14px;
                transition: all 0.3s ease;
            }
            .logo-button:hover {
                background: rgba(255,255,255,0.18);
                transform: translateY(-2px);
            }
            @media (max-width: 768px) {
                .topbar {
                    padding: 20px 24px;
                    margin-bottom: 20px;
                }
                .topbar .brand {
                    font-size: 26px;
                }
                .topbar .nav-text {
                    font-size: 13px;
                }
                .logo-button {
                    padding: 10px 16px;
                    font-size: 12px;
                }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_top_navigation():
    st.markdown(
        """
        <div class='topbar'>
            <div style='display:flex; flex-wrap: wrap; align-items:center; justify-content:space-between; gap:20px;'>
                <div style='display:flex; flex-direction:column; flex:1; min-width:200px;'>
                    <span class='brand'>MyBrand</span>
                    <span class='nav-text'>SaaS analytics, forecasting and customer insights</span>
                </div>
                <div style='display:flex; align-items:center; gap:12px; flex-wrap:wrap;'>
                    <button class='logo-button'>Logo</button>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main():
    apply_theme()

    try:
        supabase_client = SupabaseClient()
    except Exception as e:
        st.error(f"Failed to initialize Supabase client: {str(e)}")
        st.info("Make sure SUPABASE_URL and SUPABASE_KEY are set in .env")
        return

    # Render dashboard
    render_top_navigation()

    st.markdown("---")

    tabs = st.tabs(PAGE_OPTIONS)

    with tabs[0]:
        render_dashboard(supabase_client)

    with tabs[1]:
        render_customer_analytics(supabase_client)

    with tabs[2]:
        render_revenue_analytics(supabase_client)

    with tabs[3]:
        render_churn_prediction(supabase_client)

    with tabs[4]:
        render_reports(supabase_client)


if __name__ == "__main__":
    main()
