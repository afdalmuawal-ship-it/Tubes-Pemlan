import os
from dotenv import load_dotenv
load_dotenv()
class AppSettings:
    def __init__(self):
        self.app_env = os.getenv("APP_ENV", "development")
        self.app_port = int(os.getenv("APP_PORT", 8000))
        self.database_url = os.getenv("DATABASE_URL", "memory://booking")
        self.api_secret = os.getenv("API_SECRET_KEY", "local-secret")
        self.ai_api_key = os.getenv("AI_API_KEY", "")
    def display_status(self):
        print(f"Environment: {self.app_env} | Port: {self.app_port}")
        print(f"Database: {self.database_url.split('@')[-1]} | Secret: {self.api_secret[:3]}***")
