import json
import tempfile
import unittest
from pathlib import Path

from tools.ci.check_project_integrity import check_project, Issue, strip_jump_prefix


ROOT = Path(__file__).resolve().parents[1]


class ProjectIntegrityTests(unittest.TestCase):
    def test_current_project_has_no_integrity_issues_for_reachable_nodes(self):
        issues = check_project(ROOT)
        messages = [issue.format() for issue in issues]
        self.assertEqual(messages, [])

    def test_strip_jump_prefix_handles_maafw_jumpback_nodes(self):
        self.assertEqual(strip_jump_prefix('[JumpBack]panduan_zhujiemian'), 'panduan_zhujiemian')
        self.assertEqual(strip_jump_prefix('panduan_zhujiemian'), 'panduan_zhujiemian')

    def test_missing_custom_recognition_in_reachable_entry_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pipeline_dir = root / 'assets' / 'resource' / 'base' / 'pipeline'
            pipeline_dir.mkdir(parents=True)
            (root / 'assets').mkdir(exist_ok=True)
            (root / 'agent' / 'custom' / 'recognition').mkdir(parents=True)
            (root / 'agent' / 'custom' / 'action').mkdir(parents=True)
            (root / 'assets' / 'interface.json').write_text(json.dumps({
                'task': [{'name': '测试任务', 'entry': 'start'}],
                'option': {},
                'preset': []
            }, ensure_ascii=False), encoding='utf-8')
            (pipeline_dir / 'test.json').write_text(json.dumps({
                'start': {'recognition': 'Custom', 'custom_recognition': 'missing_reco'}
            }, ensure_ascii=False), encoding='utf-8')
            issues = check_project(root)
            self.assertTrue(any(issue.code == 'missing-custom-recognition' for issue in issues), [i.format() for i in issues])

    def test_unreachable_experimental_custom_nodes_are_not_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pipeline_dir = root / 'assets' / 'resource' / 'base' / 'pipeline'
            pipeline_dir.mkdir(parents=True)
            (root / 'assets').mkdir(exist_ok=True)
            (root / 'agent' / 'custom' / 'recognition').mkdir(parents=True)
            (root / 'agent' / 'custom' / 'action').mkdir(parents=True)
            (root / 'assets' / 'interface.json').write_text(json.dumps({
                'task': [{'name': '测试任务', 'entry': 'start'}],
                'option': {},
                'preset': []
            }, ensure_ascii=False), encoding='utf-8')
            (pipeline_dir / 'test.json').write_text(json.dumps({
                'start': {'next': ['done']},
                'done': {'action': 'Click', 'target': [1, 2, 3, 4]},
                'sandbox': {'recognition': 'Custom', 'custom_recognition': 'missing_reco'}
            }, ensure_ascii=False), encoding='utf-8')
            issues = check_project(root)
            self.assertFalse(any(issue.code == 'missing-custom-recognition' for issue in issues), [i.format() for i in issues])


if __name__ == '__main__':
    unittest.main()
