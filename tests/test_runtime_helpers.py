import os
import unittest
from unittest.mock import Mock, patch

from agent.custom.common.network import env_config, safe_post_json
from agent.custom.common.storage import get_int
from agent.custom.recognition.ocrNum import parse_int_or_none, parse_vitality_current


class RuntimeHelperTests(unittest.TestCase):
    def test_env_config_reads_present_values_and_reports_missing(self):
        with patch.dict(os.environ, {'A': '1'}, clear=True):
            values, missing = env_config({'a': 'A', 'b': 'B'})
        self.assertEqual(values, {'a': '1', 'b': ''})
        self.assertEqual(missing, ['B'])

    def test_safe_post_json_forwards_timeout_and_returns_json(self):
        fake_response = Mock()
        fake_response.status_code = 200
        fake_response.json.return_value = {'ok': True}
        fake_response.raise_for_status.return_value = None
        with patch('agent.custom.common.network.requests.post', return_value=fake_response) as post:
            result = safe_post_json('https://example.invalid', headers={'X': '1'}, payload={'a': 1}, timeout=3)
        self.assertTrue(result.ok)
        self.assertEqual(result.data, {'ok': True})
        self.assertEqual(post.call_args.kwargs['timeout'], 3)

    def test_get_int_defaults_for_missing_or_invalid_values(self):
        self.assertEqual(get_int({'task': {'count': 5}}, 'task', 'count', default=0), 5)
        self.assertEqual(get_int({'task': {'count': 'bad'}}, 'task', 'count', default=7), 7)
        self.assertEqual(get_int({}, 'task', 'count', default=9), 9)

    def test_ocr_number_parsers_do_not_raise_on_bad_text(self):
        self.assertEqual(parse_int_or_none('50'), 50)
        self.assertIsNone(parse_int_or_none('5O'))
        self.assertEqual(parse_vitality_current('245/800'), 245)
        self.assertIsNone(parse_vitality_current('活力未知'))


if __name__ == '__main__':
    unittest.main()
