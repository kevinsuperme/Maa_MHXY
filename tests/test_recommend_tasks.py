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

    def test_timed_activity_requires_team_size(self):
        names = [
            item['name']
            for item in recommend_tasks(
                ROOT,
                level=69,
                role='leader',
                date='2026-07-11',
                time_text='15:30',
                team_size=1,
            )
        ]
        self.assertNotIn('降妖伏魔', names)

    def test_available_minutes_limits_recommendations(self):
        tasks = recommend_tasks(
            ROOT,
            level=69,
            role='leader',
            date='2026-07-09',
            time_text='10:00',
            available_minutes=25,
        )
        self.assertLessEqual(sum(item['estimated_minutes'] for item in tasks), 25)
        self.assertEqual(tasks[0]['name'], '福利签到')

    def test_profit_goal_prioritizes_profit_tasks(self):
        tasks = recommend_tasks(
            ROOT,
            level=115,
            role='leader',
            date='2026-07-09',
            time_text='10:00',
            goal='profit',
            available_minutes=70,
        )
        self.assertIn(tasks[0]['name'], {'宝图任务', '挖宝图', '运镖普通'})


if __name__ == '__main__':
    unittest.main()
