import unittest

from agent.custom.common.ocr import sort_ocr_results_by_position
from agent.custom.common.question_solver import QuestionBank, QuestionSolver, extract_choice_letter


class DummyOCR:
    def __init__(self, text, box):
        self.text = text
        self.box = box


class QuestionSolverTests(unittest.TestCase):
    def test_exact_match_returns_answer_with_full_confidence(self):
        solver = QuestionSolver(QuestionBank({'长安城驿站老板在哪？': ['长安城280,43']}))
        result = solver.solve('长安城驿站老板在哪？')
        self.assertEqual(result.answers, ['长安城280,43'])
        self.assertEqual(result.confidence, 100)
        self.assertEqual(result.match_type, '精确匹配')

    def test_fuzzy_match_ignores_punctuation_and_spacing(self):
        solver = QuestionSolver(QuestionBank({'金克什么？': ['木']}), threshold=70)
        result = solver.solve(' 金 克 什么 ')
        self.assertEqual(result.answers, ['木'])
        self.assertGreaterEqual(result.confidence, 70)

    def test_low_confidence_returns_empty_answers(self):
        solver = QuestionSolver(QuestionBank({'金克什么？': ['木']}), threshold=95)
        result = solver.solve('完全不同的问题')
        self.assertEqual(result.answers, [])
        self.assertEqual(result.match_type, '低于阈值')

    def test_extract_choice_letter_accepts_verbose_ai_answer(self):
        self.assertEqual(extract_choice_letter('答案是 C。', ['A', 'B', 'C', 'D']), 'C')
        self.assertIsNone(extract_choice_letter('无法确定', ['A', 'B']))

    def test_ocr_results_sort_by_row_then_column(self):
        results = [DummyOCR('B', [90, 10, 10, 10]), DummyOCR('A', [10, 12, 10, 10]), DummyOCR('C', [5, 60, 10, 10])]
        sorted_results = sort_ocr_results_by_position(results, row_height_threshold=20)
        self.assertEqual([r.text for r in sorted_results], ['A', 'B', 'C'])


if __name__ == '__main__':
    unittest.main()
