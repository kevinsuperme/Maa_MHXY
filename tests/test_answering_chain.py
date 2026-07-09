import unittest

from agent.custom.common.answering import (
    ChoiceQuestion,
    build_choice_prompt,
    choose_option_by_answers,
    clean_question_label,
    parse_ai_choice,
)


class AnsweringChainTests(unittest.TestCase):
    def test_build_choice_prompt_filters_empty_options(self):
        question = ChoiceQuestion(
            text="金克什么？",
            options={"A": "木", "B": "", "C": "水"},
        )

        prompt = build_choice_prompt(question)

        self.assertIn("问题：金克什么？", prompt)
        self.assertIn("A: 木", prompt)
        self.assertIn("C: 水", prompt)
        self.assertNotIn("B:", prompt)

    def test_parse_ai_choice_accepts_verbose_response(self):
        question = ChoiceQuestion(text="题目", options={"A": "甲", "B": "乙"})

        decision = parse_ai_choice("答案是 B。", question)

        self.assertEqual(decision.choice, "B")
        self.assertEqual(decision.reason, "ai_response")
        self.assertFalse(decision.fallback)

    def test_parse_ai_choice_falls_back_to_first_valid_option(self):
        question = ChoiceQuestion(text="题目", options={"A": "甲", "C": "丙"})

        decision = parse_ai_choice("无法确定", question, fallback_choice="A")

        self.assertEqual(decision.choice, "A")
        self.assertTrue(decision.fallback)

    def test_choose_option_by_answers_matches_answer_text(self):
        decision = choose_option_by_answers(
            options={"A": "木", "B": "火", "C": "土"},
            answers=['"木"', "金"],
        )

        self.assertEqual(decision.choice, "A")
        self.assertEqual(decision.reason, "local_bank")

    def test_clean_question_label_removes_progress_prefix_and_suffix(self):
        self.assertEqual(clean_question_label("第3题：长安城驿站老板在哪？（1/10）"), "长安城驿站老板在哪？")


if __name__ == "__main__":
    unittest.main()
