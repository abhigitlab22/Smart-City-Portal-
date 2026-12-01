"""Central application configuration loaded from environment variables."""
import os
from dotenv import load_dotenv

load_dotenv()

# MySQL connection settings. Keep real credentials in your local .env file.
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "smartcity")

DB_CONFIG = {
    "host": DB_HOST,
    "port": DB_PORT,
    "user": DB_USER,
    "password": DB_PASSWORD,
    "database": DB_NAME,
}

AGENCY_MASTER_PASSWORD = os.getenv("AGENCY_MASTER_PASSWORD", "")
REFRESH_INTERVAL_MS = int(os.getenv("REFRESH_INTERVAL_MS", "5000"))

# Optional Twilio settings. Leave blank to disable SMS.
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_PHONE = os.getenv("TWILIO_PHONE", "")
