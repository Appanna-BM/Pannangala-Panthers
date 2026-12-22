import os
from dotenv import load_dotenv

load_dotenv()

TURNSTILE_SITE_KEY = os.getenv("TURNSTILE_SITE_KEY")
TURNSTILE_SECRET_KEY = os.getenv("TURNSTILE_SECRET_KEY")

db_config = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.environ["DB_PASSWORD"],
    "database": os.getenv("DB_NAME", "pannangala_Panthers"),
}

PANTHERS_EMAIL = os.getenv("PANTHERS_EMAIL")
PANTHERS_EMAIL_PASSWORD = os.getenv("PANTHERS_EMAIL_PASSWORD")

