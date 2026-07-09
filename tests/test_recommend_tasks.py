import unittest
from pathlib import Path

from tools.planner.recommend_tasks import recommend_tasks, load_profiles, load_activity_calendar

ROOT = Path(__file__).resolve().parents[1]


class RecommendTasksTests(unittest.TestCase):
    def test_69_leader_recommendation_prefers_320_chain(self):
        names = [item['name'] for item in recommend_tasks(ROOT, level=69, role='leader', date='2026-07-09', time_text='10:00')]
        self.assertIn('创建队伍', names)
        self.assertIn('副本320(69)', names)
        self.assertNotIn('副本520(89/115)', names)

    def test_115_leader_recommendation_prefers_520_chain(self):
        names = [item['name'] for item in recommend_tasks(ROOT, level=115, role='leader', date='2026-07-09', time_text='10:00')]
        self.assertIn('副本520(89/115)', names)
        self.assertNotIn('副本320(69)', names)

    def test_timed_activity_is_added_when_window_matches(self):
        names = [item['name'] for item in recommend_tasks(ROOT, level=69, role='leader', date='2026-07-11', time_text='15:30')]
        self.assertIn('降妖伏魔', names)


if __name__ == '__main__':
    unittest.main()
