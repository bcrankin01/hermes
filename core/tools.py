from core.garmin import get_daily_summary
from core.goals import add_goal, complete_goal, list_goals


def get_health_summary(day: str | None = None) -> dict:
    """Get the user's Garmin health data for a specific day: steps, activity,
    heart rate, sleep, and stress/body battery.

    Args:
      day: Date in YYYY-MM-DD format. Omit for today's data.
    """
    return get_daily_summary(day)


TOOLS = [get_health_summary, add_goal, list_goals, complete_goal]
