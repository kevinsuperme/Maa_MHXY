"""Evaluate whether a planned high-value activity is ready to execute."""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

try:
    from tools.planner.recommend_tasks import _parse_time, activity_matches_runtime, load_activity_calendar
except ImportError:  # pragma: no cover
    from recommend_tasks import _parse_time, activity_matches_runtime, load_activity_calendar


@dataclass(frozen=True)
class ActivityReadiness:
    activity_id: str
    name: str
    ready: bool
    score: int
    blockers: list[str]
    route: dict[str, Any]


def load_candidates(root: Path) -> dict[str, dict[str, Any]]:
    path = root / "assets" / "knowledge" / "high_value_activity_candidates.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    return {item["id"]: item for item in data.get("candidates", [])}


def load_activity_routes(root: Path) -> dict[str, dict[str, Any]]:
    path = root / "assets" / "knowledge" / "activity_routes.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    return {item["id"]: item for item in data.get("routes", [])}


def _calendar_by_id(root: Path) -> dict[str, dict[str, Any]]:
    return {item["id"]: item for item in load_activity_calendar(root).get("activities", [])}


def evaluate_activity_readiness(
    root: Path,
    *,
    activity_id: str,
    level: int,
    team_size: int,
    date: str,
    time_text: str,
    role: str = "leader",
) -> ActivityReadiness:
    candidates = load_candidates(root)
    routes = load_activity_routes(root)
    calendar = _calendar_by_id(root)
    candidate = candidates[activity_id]
    activity = calendar.get(activity_id, candidate)
    blockers: list[str] = []

    if int(level) < int(candidate.get("min_level", 0)):
        blockers.append("等级不足")
    if int(team_size) < int(candidate.get("min_team_size", 1)):
        blockers.append("队伍人数不足")

    date_obj = datetime.strptime(date, "%Y-%m-%d")
    now = _parse_time(time_text)
    if not activity_matches_runtime(activity, date_obj, now, int(level), role, team_size=int(team_size)):
        blockers.append("不在活动时间窗")

    missing_assets = [asset for asset in candidate.get("required_assets", []) if str(asset).startswith("missing:")]
    if missing_assets:
        blockers.append("资源未就绪")

    ready = not blockers
    score = int(candidate.get("readiness_score", 0))
    if not ready:
        score = max(0, score - 30 * len(blockers))
    return ActivityReadiness(
        activity_id=activity_id,
        name=str(candidate.get("name", activity_id)),
        ready=ready,
        score=score,
        blockers=blockers,
        route=routes.get(activity_id, {}),
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate high-value activity readiness")
    parser.add_argument("--root", default=".")
    parser.add_argument("--activity-id", required=True)
    parser.add_argument("--level", type=int, required=True)
    parser.add_argument("--team-size", type=int, required=True)
    parser.add_argument("--date", required=True)
    parser.add_argument("--time", dest="time_text", required=True)
    parser.add_argument("--role", default="leader")
    args = parser.parse_args()
    result = evaluate_activity_readiness(
        Path(args.root).resolve(),
        activity_id=args.activity_id,
        level=args.level,
        team_size=args.team_size,
        date=args.date,
        time_text=args.time_text,
        role=args.role,
    )
    print(json.dumps(asdict(result), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
