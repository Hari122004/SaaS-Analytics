import streamlit as st
import hashlib
from datetime import datetime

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
                background: linear-gradient(135deg, #0e1117 0%, #1a1f2e 100%);
            }
            .login-card {
                background: #161b22;
                padding: 40px;
                border-radius: 10px;
                box-shadow: 0 8px 32px rgba(0,0,0,0.3);
                width: 100%;
                max-width: 420px;
            }
            .login-card h1 {
                text-align: center;
                color: #58a6ff;
                margin-bottom: 30px;
                font-size: 30px;
            }
            .login-card .stTextInput>div>label {
                color: #cbd5e1;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    col_center = st.columns([1, 2, 1])[1]
    with col_center:
        st.markdown("<div class='login-card'>", unsafe_allow_html=True)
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
            
            # Demo credentials info (hidden by default)
            with st.expander("Show demo credentials"):
                st.info("For local testing only. Do not use in production.")
                st.code("""
Email: admin@example.com
Password: admin123

Or:

Email: user@example.com
Password: user123
                """)

        st.markdown("</div>", unsafe_allow_html=True)

    return False
