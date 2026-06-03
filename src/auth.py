import streamlit as st
import streamlit.components.v1 as components
import hashlib
from datetime import datetime

from src.supabase_client import SupabaseClient

class SimpleAuth:
    """Simple authentication system without Supabase"""
    
    # In-memory user database (replace with real database if needed)
    USERS_DB = {
        "admin@example.com": {
            "password": hashlib.sha256("admin123".encode()).hexdigest(),
            "name": "Admin User",
            "created_at": datetime.now()
        },
        "user@example.com": {
            "password": hashlib.sha256("user123".encode()).hexdigest(),
            "name": "Test User",
            "created_at": datetime.now()
        }
    }

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password with SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()

    @staticmethod
    def register(email: str, password: str, name: str) -> tuple[bool, str]:
        """Register new user"""
        if email in SimpleAuth.USERS_DB:
            return False, "Email already registered"
        
        if not email or not password or not name:
            return False, "All fields required"
        
        if len(password) < 6:
            return False, "Password must be at least 6 characters"
        
        SimpleAuth.USERS_DB[email] = {
            "password": SimpleAuth.hash_password(password),
            "name": name,
            "created_at": datetime.now()
        }
        
        return True, "Registration successful! You can now login."

    @staticmethod
    def login(email: str, password: str) -> tuple[bool, str, dict]:
        """Login user"""
        if email not in SimpleAuth.USERS_DB:
            return False, "Email not found", {}
        
        user = SimpleAuth.USERS_DB[email]
        password_hash = SimpleAuth.hash_password(password)
        
        if user["password"] != password_hash:
            return False, "Incorrect password", {}
        
        user_data = {
            "email": email,
            "name": user["name"],
            "created_at": str(user["created_at"])
        }
        
        return True, "Login successful", user_data

    @staticmethod
    def is_authenticated() -> bool:
        """Check if user is authenticated"""
        return st.session_state.get("authenticated", False)

    @staticmethod
    def logout():
        """Logout user"""
        st.session_state["authenticated"] = False
        st.session_state["user_email"] = None
        st.session_state["user_name"] = None
        st.session_state["user_data"] = None

    @staticmethod
    def set_authenticated(email: str, name: str):
        """Set user as authenticated"""
        st.session_state["authenticated"] = True
        st.session_state["user_email"] = email
        st.session_state["user_name"] = name


def _get_query_params():
    if hasattr(st, "experimental_get_query_params"):
        return st.experimental_get_query_params()
    if hasattr(st, "_get_query_params"):
        return st._get_query_params()
    if hasattr(st, "query_params"):
        return st.query_params
    return {}


def _set_query_params(params=None):
    if params is None:
        params = {}
    if hasattr(st, "experimental_set_query_params"):
        st.experimental_set_query_params(**params)
    elif hasattr(st, "_set_query_params"):
        st._set_query_params(params)
    elif hasattr(st, "query_params"):
        st.experimental_set_query_params(**params)


def _process_google_redirect() -> None:
    """Handle OAuth redirect parameters from Supabase Google sign-in."""
    params = _get_query_params()
    if "access_token" in params and "refresh_token" in params:
        access_token = params["access_token"][0]
        refresh_token = params["refresh_token"][0]

        try:
            supabase_client = SupabaseClient()
            if supabase_client.set_session(access_token, refresh_token):
                user = supabase_client.get_current_user()
                if user:
                    email = getattr(user, "email", "")
                    metadata = getattr(user, "user_metadata", {}) or {}
                    name = metadata.get("name") or email
                    SimpleAuth.set_authenticated(email, name)

                    _set_query_params({})
                    st.success("Google sign in successful. Redirecting...")
                    st.experimental_rerun()
        except Exception as error:
            st.error(f"Google auth redirect failed: {error}")


def _render_google_oauth_browser_handler() -> None:
    components.html(
        """
        <script>
        const params = new URLSearchParams(window.location.search);
        if (!params.has('access_token') && window.location.hash.length > 0) {
            const hash = window.location.hash.substring(1);
            const hashParams = new URLSearchParams(hash);
            for (const [key, value] of hashParams.entries()) {
                params.set(key, value);
            }
            const newUrl = window.location.origin + window.location.pathname + '?' + params.toString();
            window.history.replaceState(null, '', newUrl);
            window.location.reload();
        }
        </script>
        """,
        height=0,
    )


def render_login_page() -> bool:
    """
    Render login/register page
    Returns True if user is now authenticated
    """
    st.markdown(
        """
        <style>
            .login-container {
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                margin: 0 !important;
                padding: 0 !important;
                background: linear-gradient(135deg, #0e1117 0%, #1a1f2e 100%);
            }
            .login-card {
                background: #161b22;
                padding: 40px 32px;
                border-radius: 10px;
                box-shadow: 0 8px 32px rgba(0,0,0,0.3);
                width: 100%;
                max-width: 520px;
                margin-top: 0 !important;
            }
            .login-card h1 {
                text-align: center;
                color: #58a6ff;
                margin: 0 0 18px 0;
                font-size: 32px;
            }
            .login-card label,
            .login-card .stTextInput>div>label,
            .login-card .stTextInput label,
            .login-card .stTextInput > div > label,
            .login-card .stTextInput .css-1kyxreq {
                color: #cbd5e1 !important;
                font-weight: 600 !important;
            }
            .login-card .stTextInput input,
            .login-card .stTextInput textarea,
            .login-card .stTextInput .css-1d391kg {
                color: #f8fafc !important;
            }
            .login-card .stTextInput input::placeholder,
            .login-card .stTextInput textarea::placeholder {
                color: rgba(203,213,225,0.65) !important;
            }
            .stApp {
                background-color: #0e1117 !important;
            }
            section.main {
                padding-top: 0 !important;
            }
            .css-ffhzg2, .css-1outpf7, .css-1v3fvcr, .css-1lcbmhc {
                padding-top: 0 !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    _render_google_oauth_browser_handler()
    _process_google_redirect()

    col_center = st.columns([1, 2, 1])[1]
    with col_center:
        st.markdown("<div class='login-container'><div class='login-card'>", unsafe_allow_html=True)
        st.markdown("<h1>SaaS Analytics</h1>", unsafe_allow_html=True)

        mode = st.radio("Select action", ["Login", "Register"], horizontal=True)

        if mode == "Register":
            st.subheader("Create New Account")
            name = st.text_input("Full name", key="reg_name", placeholder="Enter your full name")
            email = st.text_input("Email", key="reg_email", placeholder="Enter your email")
            password = st.text_input("Password", type="password", key="reg_password", placeholder="At least 6 characters")
            password_confirm = st.text_input("Confirm Password", type="password", key="reg_password_confirm", placeholder="Confirm your password")
            
            if st.button("Create Account", use_container_width=True):
                if password != password_confirm:
                    st.error("Passwords do not match")
                else:
                    success, message = SimpleAuth.register(email, password, name)
                    if success:
                        st.success(message)
                        st.info("Please login with your credentials")
                    else:
                        st.error(message)

        else:
            st.subheader("Sign In")

            supabase_client = None
            google_error = None
            try:
                supabase_client = SupabaseClient()
            except Exception as e:
                google_error = str(e)

            email = st.text_input("Email", key="login_email", placeholder="Enter your email")
            password = st.text_input("Password", type="password", key="login_password", placeholder="Enter your password")
            
            if st.button("Sign in", use_container_width=True, type="primary"):
                if not email or not password:
                    st.error("Please fill in all fields.")
                else:
                    success, message, user_data = SimpleAuth.login(email, password)
                    if success:
                        SimpleAuth.set_authenticated(email, user_data.get("name", email))
                        st.success("Login successful! Redirecting...")
                        st.rerun()
                    else:
                        st.error(message)

            st.markdown("<div style='margin: 18px 0; text-align:center; color:#888;'>or</div>", unsafe_allow_html=True)

            google_oauth_url = st.session_state.get("google_oauth_url")

            if supabase_client:
                if st.button("Sign in with Google", use_container_width=True):
                    success, result = supabase_client.sign_in_with_google()
                    if success:
                        st.session_state["google_oauth_url"] = result
                        google_oauth_url = result
                    else:
                        st.error(result)

                if google_oauth_url:
                    st.markdown(
                        f"<div style='margin-top: 12px; text-align:center;'>"
                        f"<a href='{google_oauth_url}' style='display:inline-block; background:#4285F4; color:#fff; padding:12px 20px; border-radius:8px; text-decoration:none; font-weight:600;'>"
                        "Continue with Google</a></div>",
                        unsafe_allow_html=True,
                    )

            else:
                st.info(
                    "Google sign-in is unavailable. Configure Supabase and set SUPABASE_URL, SUPABASE_KEY, and SUPABASE_REDIRECT_URL."
                )
                if google_error:
                    st.caption(google_error)

        st.markdown("</div></div>", unsafe_allow_html=True)
