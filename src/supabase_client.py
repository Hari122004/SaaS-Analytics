import os
import json
from supabase import create_client
from src.config import settings
from src.data import DataRepository

try:
    import openai
except ImportError:
    openai = None


class SupabaseClient:

    def __init__(self):

        if not settings.SUPABASE_URL or not settings.SUPABASE_KEY:
            raise ValueError(
                "SUPABASE_URL and SUPABASE_KEY must be set in .env"
            )

        # Supabase connection
        self.client = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_KEY
        )

        self.auth = self.client.auth
        self.repo = DataRepository(self.client)

        self.user_metadata = {}
        
        # Debug: Verify connection
        try:
            # Test basic connectivity
            session = self.auth.get_session()
        except Exception as e:
            print(f"[DEBUG] Initial auth check: {str(e)}")


    # =================================================
    # EMAIL LOGIN
    # =================================================

    def login_user(
        self,
        email: str,
        password: str
    ) -> tuple[bool, str]:

        if not email or not password:
            return False, "Email and password required"

        try:

            response = self.auth.sign_in_with_password(
                {
                    "email": email,
                    "password": password
                }
            )

            user = getattr(response, "user", None)


            if user:

                self.user_metadata = (
                    user.user_metadata
                    if user.user_metadata
                    else {}
                )

                return True, "Login successful"


            return False, "Invalid credentials"


        except Exception as e:

            return False, str(e)



    # =================================================
    # REGISTER USER
    # =================================================

    def register_user(
        self,
        email: str,
        password: str,
        name: str
    ) -> tuple[bool, str]:


        if not email or not password or not name:
            return False, "All fields required"


        try:

            response = self.auth.sign_up(
                {
                    "email": email,
                    "password": password,
                    "options": {

                        "data": {
                            "name": name
                        }

                    }
                }
            )


            user = getattr(response, "user", None)


            if user:

                # Save profile in public users table

                result = self.repo.insert_record(
                    "users",
                    {
                        "email": email,
                        "name": name
                    }
                )


                if result.get("error"):

                    return (
                        False,
                        result["error"]
                    )


                return (
                    True,
                    "Registration successful"
                )


            return (
                False,
                "Registration failed"
            )


        except Exception as e:

            return False, str(e)



    # =================================================
    # GOOGLE LOGIN  (SUPABASE 2.4.2)
    # =================================================

    def sign_in_with_google(self) -> tuple[bool, str]:
        redirect_to = settings.SUPABASE_REDIRECT_URL

        try:
            # Use the correct Supabase Python SDK method for OAuth
            response = self.auth.sign_in_with_oauth({
                "provider": "google",
                "options": {
                    "redirect_to": redirect_to,
                    "scopes": "email profile"
                }
            })

            # Extract URL from response
            google_url = None
            
            # Handle different response formats
            if response:
                if hasattr(response, 'url'):
                    google_url = response.url
                elif hasattr(response, 'data') and hasattr(response.data, 'url'):
                    google_url = response.data.url
                elif isinstance(response, dict):
                    google_url = response.get('url') or response.get('data', {}).get('url')

            if google_url:
                return True, google_url
            else:
                return False, "Unable to generate Google OAuth URL"

        except Exception as e:
            error_msg = str(e)
            print(f"[DEBUG] Google OAuth Error: {error_msg}")
            print(f"[DEBUG] Error type: {type(e)}")
            
            # Provide helpful error messages
            if "Unsupported provider" in error_msg or "Provider" in error_msg:
                return False, (
                    "⚠️ Google OAuth is NOT configured in Supabase.\n\n"
                    "**TO FIX THIS:**\n"
                    "1. Go to Supabase Dashboard → Authentication → Providers\n"
                    "2. Enable **Google** provider\n"
                    "3. Add your Google OAuth credentials:\n"
                    "   - Client ID\n"
                    "   - Client Secret\n"
                    "4. Add redirect URI: `http://localhost:8501`\n\n"
                    "Get credentials from: https://console.cloud.google.com/"
                )
            elif "redirect_to" in error_msg.lower():
                return False, (
                    f"❌ Invalid redirect URL: `{redirect_to}`\n\n"
                    "Check SUPABASE_REDIRECT_URL in your .env file"
                )
            
            return False, f"❌ Google OAuth Error:\n{error_msg}"




    # =================================================
    # GET CURRENT SESSION
    # =================================================

    def get_current_user(self):

        try:

            session = (
                self.auth.get_session()
            )


            if session:

                return session.user


            return None


        except Exception:

            return None

    def set_session(self, access_token: str, refresh_token: str) -> bool:
        try:
            self.auth.set_session(access_token, refresh_token)
            return True
        except Exception as e:
            print(f"[DEBUG] set_session error: {e}")
            return False

    # =================================================
    # LOGOUT
    # =================================================

    def logout(self):

        try:

            self.auth.sign_out()

            return True


        except Exception:

            return False





    # =================================================
    # AI BUSINESS INSIGHT GENERATOR
    # =================================================

    def generate_business_insight(
        self,
        summary: dict
    ) -> str:



        if (
            settings.OPENAI_API_KEY
            and openai
        ):


            try:


                openai.api_key = (
                    settings.OPENAI_API_KEY
                )



                prompt = f"""
You are an expert SaaS business analyst.

Analyze these metrics:

{json.dumps(summary, indent=2)}

Return:

1. Three business insights
2. Customer growth suggestions
3. Revenue improvement strategy
4. Churn reduction recommendation
"""



                response = (
                    openai.ChatCompletion.create(

                        model="gpt-3.5-turbo",

                        messages=[
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ],

                        max_tokens=300,

                        temperature=0.7
                    )

                )



                return (
                    response
                    .choices[0]
                    .message
                    .content
                )


            except Exception:

                pass



        return """
AI Insight Engine

• Track inactive customers
• Improve customer engagement
• Focus on high revenue customers
• Reduce churn risk customers
• Promote subscription upgrades
"""
