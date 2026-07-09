"""Role/profile based task recommender for Maa_MHXY."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, time
from pathlib import Path
from typing import Any


WEEKDAY_NAMES = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def load_profiles(root: Path) -> dict[str, Any]:
    return json.loads((root / "assets" / "knowledge" / "task_profiles.json").read_text(encoding="utf-8"))


def load_activity_calendar(root: Path) -> dict[str, Any]:
    return json.loads((root / "assets" / "knowledge" / "activity_calendar.json").read_text(encoding="utf-8"))


def _parse_time(text: str) -> time:
    hour, minute = [int(part) for part in text.split(":", 1)]
    return time(hour=hour, minute=minute)


def _in_window(now: time, start_text: str, end_text: str) -> bool:
    start = _parse_time(start_text)
    end = _parse_time(end_text)
    if start <= end:
        return start <= now <= end
    return now >= start or now <= end


def _profile_key(level: int, role: str) -> str:
    if role == "member":
        return "member_daily"
    if level <= 69:
        return "leader_69_daily"
    return "leader_115_daily"


def _weekday_matches(schedule: dict[str, Any], weekday: str) -> bool:
    if "weekday" in schedule:
        return schedule["weekday"] == weekday
    if "weekdays" in schedule:
        return weekday in schedule["weekdays"]
    return True


def _month_weekday_ordinal(date: datetime) -> int:
    return ((date.day - 1) // 7) + 1


def activity_matches_runtime(
    activity: dict[str, Any],
    date: datetime,
    now: time,
    level: int,
    role: str,
    team_size: int = 5,
) -> bool:
    if level < int(activity.get("min_level", 0)):
        return False
    if team_size < int(activity.get("min_team_size", 1)):
        return False
    required_role = activity.get("role")
    if required_role and required_role not in {role, "any"}:
        return False
    schedule = activity.get("schedule", {})
    weekday = WEEKDAY_NAMES[date.weekday()]
    if not _weekday_matches(schedule, weekday):
        return False
    if "month_weekday_ordinal" in schedule:
        # 1 = first matching weekday in month, 2 = second, etc.
        ordinal = int(schedule["month_weekday_ordinal"])
        if _month_weekday_ordinal(date) != ordinal:
            return False
    return _in_window(now, activity["start"], activity["end"])


def _with_task_defaults(item: dict[str, Any]) -> dict[str, Any]:
    task = dict(item)
    task.setdefault("estimated_minutes", 10)
    task.setdefault("priority", 50)
    task.setdefault("goal_tags", ["stable"])
    return task


def _goal_score(task: dict[str, Any], goal: str) -> tuple[int, int]:
    tags = set(task.get("goal_tags", []))
    goal_bonus = 100 if goal in tags else 0
    stable_bonus = 20 if goal == "stable" and "stable" in tags else 0
    return goal_bonus + stable_bonus + int(task.get("priority", 0)), -int(task.get("estimated_minutes", 0))


def _apply_budget(tasks: list[dict[str, Any]], available_minutes: int | None, goal: str) -> list[dict[str, Any]]:
    if available_minutes is None:
        return tasks
    budget = max(0, int(available_minutes))
    ordered = sorted(tasks, key=lambda task: _goal_score(task, goal), reverse=True)
    selected: list[dict[str, Any]] = []
    spent = 0
    for task in ordered:
        minutes = int(task.get("estimated_minutes", 10))
        if minutes <= 0:
            minutes = 1
            task["estimated_minutes"] = minutes
        if spent + minutes > budget:
            continue
        selected.append(task)
        spent += minutes
    return selected


def recommend_tasks(
    root: Path,
    level: int,
    role: str,
    date: str,
    time_text: str,
    *,
    team_size: int = 5,
    available_minutes: int | None = None,
    goal: str = "stable",
) -> list[dict[str, Any]]:
    profiles = load_profiles(root)
    calendar = load_activity_calendar(root)
    key = _profile_key(level, role)
    recommendations = [_with_task_defaults(item) for item in profiles["profiles"][key]["tasks"]]
    date_obj = datetime.strptime(date, "%Y-%m-%d")
    now = _parse_time(time_text)
    for activity in calendar["activities"]:
        if activity_matches_runtime(activity, date_obj, now, level, role, team_size=team_size):
            recommendations.append({
                "name": activity["name"],
                "entry": activity.get("planned_entry", "planned"),
                "reason": activity.get("reason", "当前时间窗口可执行"),
                "status": activity.get("status", "planned"),
                "estimated_minutes": int(activity.get("estimated_minutes", 20)),
                "priority": int(activity.get("priority", 70)),
                "goal_tags": activity.get("goal_tags", ["activity"]),
            })
    return _apply_budget(recommendations, available_minutes, goal)


def main() -> int:
    parser = argparse.ArgumentParser(description="Recommend Maa_MHXY_MG tasks by role, level and time")
    parser.add_argument("--root", default=".")
    parser.add_argument("--level", type=int, required=True)
    parser.add_argument("--role", choices=["leader", "member"], required=True)
    parser.add_argument("--date", required=True, help="YYYY-MM-DD")
    parser.add_argument("--time", dest="time_text", required=True, help="HH:MM")
    parser.add_argument("--team-size", type=int, default=5)
    parser.add_argument("--available-minutes", type=int)
    parser.add_argument("--goal", choices=["stable", "profit", "activity"], default="stable")
    args = parser.parse_args()
    tasks = recommend_tasks(
        Path(args.root).resolve(),
        args.level,
        args.role,
        args.date,
        args.time_text,
        team_size=args.team_size,
        available_minutes=args.available_minutes,
        goal=args.goal,
    )
    print(json.dumps({"tasks": tasks}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
