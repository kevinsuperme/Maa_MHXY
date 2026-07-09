"""Role/profile based task recommender for Maa_MHXY_MG."""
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
    return start <= now <= end


def _profile_key(level: int, role: str) -> str:
    if role == "member":
        return "member_daily"
    if level <= 69:
        return "leader_69_daily"
    return "leader_115_daily"


def _activity_matches(activity: dict[str, Any], date: datetime, now: time, level: int, role: str) -> bool:
    if level < int(activity.get("min_level", 0)):
        return False
    required_role = activity.get("role")
    if required_role and required_role != role:
        return False
    schedule = activity.get("schedule", {})
    weekday = WEEKDAY_NAMES[date.weekday()]
    if "weekday" in schedule and schedule["weekday"] != weekday:
        return False
    if "month_weekday_ordinal" in schedule:
        # 1 = first matching weekday in month, 2 = second, etc.
        ordinal = int(schedule["month_weekday_ordinal"])
        target_weekday = schedule.get("weekday")
        if target_weekday != weekday:
            return False
        current_ordinal = ((date.day - 1) // 7) + 1
        if current_ordinal != ordinal:
            return False
    return _in_window(now, activity["start"], activity["end"])


def recommend_tasks(root: Path, level: int, role: str, date: str, time_text: str) -> list[dict[str, Any]]:
    profiles = load_profiles(root)
    calendar = load_activity_calendar(root)
    key = _profile_key(level, role)
    recommendations = [dict(item) for item in profiles["profiles"][key]["tasks"]]
    date_obj = datetime.strptime(date, "%Y-%m-%d")
    now = _parse_time(time_text)
    for activity in calendar["activities"]:
        if _activity_matches(activity, date_obj, now, level, role):
            recommendations.append({
                "name": activity["name"],
                "entry": activity.get("planned_entry", "planned"),
                "reason": activity.get("reason", "当前时间窗口可执行"),
                "status": activity.get("status", "planned"),
            })
    return recommendations


def main() -> int:
    parser = argparse.ArgumentParser(description="Recommend Maa_MHXY_MG tasks by role, level and time")
    parser.add_argument("--root", default=".")
    parser.add_argument("--level", type=int, required=True)
    parser.add_argument("--role", choices=["leader", "member"], required=True)
    parser.add_argument("--date", required=True, help="YYYY-MM-DD")
    parser.add_argument("--time", dest="time_text", required=True, help="HH:MM")
    args = parser.parse_args()
    tasks = recommend_tasks(Path(args.root).resolve(), args.level, args.role, args.date, args.time_text)
    print(json.dumps({"tasks": tasks}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
