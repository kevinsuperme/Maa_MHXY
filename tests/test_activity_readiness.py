import json
import unittest
from pathlib import Path

from tools.planner.activity_readiness import evaluate_activity_readiness, load_activity_routes

ROOT = Path(__file__).resolve().parents[1]


class ActivityReadinessTests(unittest.TestCase):
    def test_candidate_metadata_contains_execution_requirements(self):
        data = json.loads((ROOT / "assets" / "knowledge" / "high_value_activity_candidates.json").read_text(encoding="utf-8"))

        self.assertGreaterEqual(len(data["candidates"]), 7)
        for item in data["candidates"]:
            for field in [
                "min_level",
                "min_team_size",
                "schedule",
                "readiness_score",
                "required_assets",
                "pipeline_plan",
            ]:
                self.assertIn(field, item)

    def test_activity_readiness_reports_ready_inside_window(self):
        result = evaluate_activity_readiness(
            ROOT,
            activity_id="jiangyao_fumo",
            level=69,
            team_size=3,
            date="2026-07-11",
            time_text="15:30",
        )

        self.assertTrue(result.ready)
        self.assertEqual(result.activity_id, "jiangyao_fumo")
        self.assertGreater(result.score, 0)

    def test_activity_readiness_blocks_when_team_size_is_insufficient(self):
        result = evaluate_activity_readiness(
            ROOT,
            activity_id="jiangyao_fumo",
            level=69,
            team_size=1,
            date="2026-07-11",
            time_text="15:30",
        )

        self.assertFalse(result.ready)
        self.assertIn("队伍人数不足", result.blockers)

    def test_activity_routes_include_skill_npc_coordinates(self):
        routes = load_activity_routes(ROOT)

        self.assertEqual(routes["jiangyao_fumo"]["entry_npc"]["name"], "鬼谷道士")
        self.assertEqual(routes["jiangyao_fumo"]["entry_npc"]["coord"], [182, 14])
        self.assertEqual(routes["huanjing_xunbao"]["entry_npc"]["coord"], [172, 93])


if __name__ == "__main__":
    unittest.main()
