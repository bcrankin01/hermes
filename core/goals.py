import json
import os
import uuid
from datetime import date
from pathlib import Path
from typing import Any

import yaml

config = yaml.safe_load(open("config.yaml")) or {}
GOALS_FILE = Path(os.path.expanduser(config.get("goals", {}).get("file", "~/.hermes/goals.json")))

VALID_TERMS = {"short_term", "long_term"}


def _load() -> list[dict[str, Any]]:
    if not GOALS_FILE.exists():
        return []
    return json.loads(GOALS_FILE.read_text())


def _save(goals: list[dict[str, Any]]) -> None:
    GOALS_FILE.parent.mkdir(parents=True, exist_ok=True)
    GOALS_FILE.write_text(json.dumps(goals, indent=2))


def add_goal(
    description: str, term: str | None = None, target_date: str | None = None
) -> dict[str, Any]:
    """Save a new goal the user told you about.

    Args:
      description: What the goal is, in the user's own words.
      term: "short_term" or "long_term". Omit if unclear from context.
      target_date: Optional target date in YYYY-MM-DD format.
    """
    goal = {
        "id": uuid.uuid4().hex[:8],
        "description": description,
        "term": term if term in VALID_TERMS else "short_term",
        "target_date": target_date,
        "status": "active",
        "created_at": date.today().isoformat(),
    }

    goals = _load()
    goals.append(goal)
    _save(goals)
    return goal


def list_goals(
    term: str | None = None, include_completed: bool | None = None
) -> list[dict[str, Any]]:
    """List the user's saved goals.

    Args:
      term: Filter to "short_term" or "long_term" goals only. Omit for both.
      include_completed: Include completed goals too. Omit or false for active goals only.
    """
    goals = _load()

    if term in VALID_TERMS:
        goals = [g for g in goals if g["term"] == term]

    if not include_completed:
        goals = [g for g in goals if g["status"] == "active"]

    return goals


def complete_goal(goal_id: str) -> dict[str, Any]:
    """Mark a goal as completed.

    Args:
      goal_id: The id of the goal to complete, as returned by list_goals.
    """
    goals = _load()

    for goal in goals:
        if goal["id"] == goal_id:
            goal["status"] = "completed"
            goal["completed_at"] = date.today().isoformat()
            _save(goals)
            return goal

    return {"error": f"No goal found with id {goal_id}"}


if __name__ == "__main__":
    print(json.dumps(list_goals(include_completed=True), indent=2))
