import os
from datetime import date
from typing import Any

from dotenv import load_dotenv
from garminconnect import Garmin

load_dotenv()

TOKENSTORE = os.path.expanduser(os.getenv("GARMIN_TOKENSTORE", "~/.garmin_tokens"))


def _prompt_mfa() -> str:
    return input("Garmin MFA code: ")


def _login() -> Garmin:
    client = Garmin(
        email=os.getenv("GARMIN_EMAIL"),
        password=os.getenv("GARMIN_PASSWORD"),
        prompt_mfa=_prompt_mfa,
    )
    client.login(TOKENSTORE)
    return client


def get_daily_summary(day: str | None = None) -> dict[str, Any]:
    """
    Steps, activities, heart rate, sleep, stress and body battery for a
    given day ('YYYY-MM-DD', defaults to today).
    """
    day = day or date.today().isoformat()
    client = _login()

    return {
        "date": day,
        "stats": client.get_stats(day),
        "activities": client.get_activities_by_date(day, day),
        "heart_rate": client.get_heart_rates(day),
        "sleep": client.get_sleep_data(day),
        "stress": client.get_stress_data(day),
        "body_battery": client.get_body_battery(day, day),
    }


if __name__ == "__main__":
    import json

    print(json.dumps(get_daily_summary(), indent=2, default=str))
