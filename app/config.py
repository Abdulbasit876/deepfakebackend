import os
from dotenv import load_dotenv

load_dotenv()  # .env file ko read karne ke liye

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "your-flask-secret-key")
    
    # 🔥 HIVE AI CONFIGURATION
    HIVE_API_KEY = os.getenv("HIVE_API_KEY") or "KM4zf7Q+vM/tpQ5gD1Ah1Q=="

    # 🔥 SUPABASE CONFIGURATION
    SUPABASE_URL = os.getenv("SUPABASE_URL") or "https://jmolyorfbdvztrlsjybi.supabase.co"
    SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY") or "sb_publishable_CCzI2o4Y893Giv6vU4NUGQ_KbH2Zjaq"
    SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")
    SUPABASE_JWT_SECRET = os.getenv("SUPABASE_JWT_SECRET")
    print(f"🔑 Token received: {SUPABASE_JWT_SECRET if SUPABASE_JWT_SECRET else 'NONE'}")
