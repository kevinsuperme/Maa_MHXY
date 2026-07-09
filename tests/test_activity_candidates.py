import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ActivityCandidatesTests(unittest.TestCase):
    def test_high_value_candidates_have_required_metadata(self):
        path = ROOT / 'assets' / 'knowledge' / 'high_value_activity_candidates.json'
        data = json.loads(path.read_text(encoding='utf-8'))
        required_ids = {'ershiba_xingsu', 'jiangyao_fumo', 'bangpai_qiangdao', 'shimen_shouwei'}
        self.assertEqual({item['id'] for item in data['candidates']}, required_ids)
        for item in data['candidates']:
            for field in ['id', 'name', 'xyq_skill_domain', 'automation_phase', 'entry_strategy', 'guards', 'acceptance']:
                self.assertIn(field, item)
            self.assertEqual(item['automation_phase'], 'planned')

    def test_planned_candidates_are_not_exposed_as_interface_tasks(self):
        interface = json.loads((ROOT / 'assets' / 'interface.json').read_text(encoding='utf-8'))
        task_names = {task['name'] for task in interface['task']}
        candidates = json.loads((ROOT / 'assets' / 'knowledge' / 'high_value_activity_candidates.json').read_text(encoding='utf-8'))
        for item in candidates['candidates']:
            self.assertNotIn(item['name'], task_names)


if __name__ == '__main__':
    unittest.main()
