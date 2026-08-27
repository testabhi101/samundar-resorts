import os
from dataclasses import dataclass
from decimal import Decimal

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "Samundar Resorts & Restaurant")
    secret_key: str = os.getenv("SECRET_KEY", "local-development-secret-change-me")
    database_url: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///./samundar_resorts.db",
    )
    partial_payment_percent: Decimal = Decimal(
        os.getenv("PARTIAL_PAYMENT_PERCENT", "25")
    )
    check_in_time: str = "11:00 AM"
    check_out_time: str = "11:00 AM"


settings = Settings()
