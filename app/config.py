
import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./zameen.db",
)
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

