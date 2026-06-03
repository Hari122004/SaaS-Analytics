import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from src.config import settings
from src.supabase_client import SupabaseClient
from src.auth import SimpleAuth, render_login_page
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
            body {background-color:#0e1117; color:#e6edf3;}
            section.main {background-color:#0e1117;}
            header, .stApp, .css-1outpf7, .css-ffhzg2 {background-color:#0e1117;}
            .topbar {
                background: linear-gradient(90deg, #0c234b, #1f4ea1, #4f7bff);
                border-radius: 0 0 26px 26px;
                padding: 20px 28px;
                margin-bottom: 20px;
                box-shadow: 0 12px 40px rgba(0,0,0,0.3);
            }
            .topbar .brand {
                color: #ffffff;
                font-size: 24px;
                font-weight: 700;
                margin-bottom: 4px;
            }
            .topbar .nav-text {
                color: rgba(255,255,255,0.85);
                font-size: 14px;
                margin-top: 4px;
            }
            .logo-button {
                background: rgba(255,255,255,0.1);
                border: 1px solid rgba(255,255,255,0.3);
                border-radius: 999px;
                color: #ffffff;
                font-weight: 600;
                padding: 12px 22px;
                cursor: pointer;
            }
            .logo-button:hover {
                background: rgba(255,255,255,0.18);
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_top_navigation():
    with st.container():
        st.markdown(
            """
            <div class='topbar'>
                <div style='display:flex; flex-wrap: wrap; align-items:center; justify-content:space-between;'>
                    <div style='display:flex; flex-direction:column;'>
                        <span class='brand'>MyBrand</span>
                        <span class='nav-text'>SaaS analytics, forecasting and customer insights</span>
                    </div>
                    <div style='display:flex; align-items:center; gap:10px; flex-wrap:wrap;'>
                        <button class='logo-button'>Logo</button>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def main():
    apply_theme()

    # Initialize session state
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False
        st.session_state["user_email"] = None
        st.session_state["user_name"] = None

    # Check authentication
    if not st.session_state["authenticated"]:
        render_login_page()
        return

    try:
        supabase_client = SupabaseClient()
    except Exception as e:
        st.error(f"Failed to initialize Supabase client: {str(e)}")
        st.info("Make sure SUPABASE_URL and SUPABASE_KEY are set in .env")
        return

    # Render dashboard
    col1, col2, col3 = st.columns([1, 1, 0.3])
    with col1:
        render_top_navigation()
    with col3:
        if st.button("🚪 Logout", use_container_width=True):
            SimpleAuth.logout()
            st.rerun()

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
