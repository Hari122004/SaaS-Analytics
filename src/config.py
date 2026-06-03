import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip()
    SUPABASE_KEY = os.getenv("SUPABASE_KEY", "").strip()
    SUPABASE_REDIRECT_URL = os.getenv("SUPABASE_REDIRECT_URL", "http://localhost:8501").strip()
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
    DEFAULT_PAGE_SIZE = 1000


settings = Settings()
