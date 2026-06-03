import os
from pathlib import Path
from dotenv import load_dotenv

dotenv_path = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(dotenv_path=dotenv_path)


def _get_config(name: str) -> str:
    value = os.getenv(name, "")
    if isinstance(value, str) and value.strip():
        return value.strip()

    try:
        import streamlit as st
        value = st.secrets.get(name, "")
    except Exception:
        value = ""

    return str(value).strip()


class Settings:
    SUPABASE_URL = _get_config("SUPABASE_URL")
    SUPABASE_KEY = _get_config("SUPABASE_KEY")
    SUPABASE_REDIRECT_URL = _get_config("SUPABASE_REDIRECT_URL") or "http://localhost:8501"
    OPENAI_API_KEY = _get_config("OPENAI_API_KEY")
    DEFAULT_PAGE_SIZE = 1000


settings = Settings()
