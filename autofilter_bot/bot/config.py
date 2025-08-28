import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = int(os.getenv("OWNER_ID", 0))
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@host:5432/database")
REDIS_URL = os.getenv("REDIS_URL")
DATABASE_CHANNEL_ID = int(os.getenv("DATABASE_CHANNEL_ID", 0))
ADMIN_CHANNEL_ID = int(os.getenv("ADMIN_CHANNEL_ID", 0))
SHORTENER_A_API_KEY = os.getenv("SHORTENER_A_API_KEY")
SHORTENER_A_API_URL = os.getenv("SHORTENER_A_API_URL")
SHORTENER_B_API_KEY = os.getenv("SHORTENER_B_API_KEY")
SHORTENER_B_API_URL = os.getenv("SHORTENER_B_API_URL")
TMDB_API_KEY = os.getenv("TMDB_API_KEY")
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))
WEB_ADMIN_USERNAME = os.getenv("WEB_ADMIN_USERNAME")
WEB_ADMIN_PASSWORD = os.getenv("WEB_ADMIN_PASSWORD")
