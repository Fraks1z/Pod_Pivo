import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
SESSION_TTL_DAYS = int(os.getenv("SESSION_TTL_DAYS", "7"))

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL не задан в .env")