import json
import unittest
from types import SimpleNamespace

from agent.custom.common.runtime import coerce_int, parse_action_param


class CustomRuntimeStabilityTests(unittest.TestCase):
    def test_custom_action_modules_import_without_maafw(self):
        import agent.custom.action.count as count_module
        import agent.custom.action.NodeSuccessNum as node_success_module

        self.assertTrue(hasattr(count_module, "countGlobal"))
        self.assertTrue(hasattr(node_success_module, "increment_node_success_count"))

    def test_parse_action_param_accepts_dict_and_bad_json(self):
        self.assertEqual(parse_action_param({"count": "2"}), {"count": "2"})
        self.assertEqual(parse_action_param(json.dumps({"count": 3})), {"count": 3})
        self.assertEqual(parse_action_param("{bad json"), {})
        self.assertEqual(parse_action_param(None), {})

    def test_coerce_int_handles_none_text_and_bad_values(self):
        self.assertEqual(coerce_int("4", default=0), 4)
        self.assertEqual(coerce_int(5.2, default=0), 5)
        self.assertEqual(coerce_int(None, default=7), 7)
        self.assertEqual(coerce_int("bad", default=9), 9)

    def test_count_global_decision_is_pure_and_safe(self):
        from agent.custom.action.count import build_global_count_decision

        decision = build_global_count_decision(
            raw_count="bad",
            params={"target_count": "2", "nextTask": "done", "LoopNode": "loop"},
        )
        self.assertEqual(decision.next_count, 1)
        self.assertEqual(decision.action, "loop")
        self.assertFalse(decision.finished)

    def test_node_success_increment_defaults_missing_storage_to_one(self):
        from agent.custom.action.NodeSuccessNum import increment_node_success_count

        storage = {}
        self.assertEqual(increment_node_success_count(storage), 1)
        self.assertEqual(storage, {"node_success": {"num": 1}})


if __name__ == "__main__":
    unittest.main()
