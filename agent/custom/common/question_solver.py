"""Unified local question-bank solver for MHXY answer tasks."""
from __future__ import annotations

import difflib
import re
from dataclasses import dataclass
from typing import Iterable, Mapping


@dataclass(frozen=True)
class SolveResult:
    question: str
    answers: list[str]
    confidence: int
    match_type: str
    matched_question: str = ""


class QuestionBank:
    def __init__(self, questions: Mapping[str, Iterable[str]]):
        self.questions = {str(question): [str(answer) for answer in answers] for question, answers in questions.items()}

    @classmethod
    def from_legacy_text(cls, content: str) -> "QuestionBank":
        pattern = r'"\s*([^"]+)\s*"\s*:\s*\[\s*([^\]]*?)\s*\]'
        questions: dict[str, list[str]] = {}
        for question, answers_blob in re.findall(pattern, content):
            quoted_answers = re.findall(r'"([^"]+)"', answers_blob)
            answers: list[str] = []
            for answer in quoted_answers or [part.strip().strip('"') for part in answers_blob.split(',')]:
                if not answer:
                    continue
                if '，' in answer:
                    answers.extend(part.strip() for part in answer.split('，') if part.strip())
                else:
                    answers.append(answer.strip())
            questions[question.strip()] = answers
        return cls(questions)


def normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[\s\t\r\n]", "", text)
    text = re.sub(r"[，,、。！？?!：:；;“”\"'（）()【】\[\]\-·—…]", "", text)
    return text


def extract_choice_letter(text: str | None, valid_choices: Iterable[str]) -> str | None:
    if not text:
        return None
    valid = {choice.upper() for choice in valid_choices}
    for char in text.strip().upper():
        if char in valid:
            return char
    return None


class QuestionSolver:
    def __init__(self, bank: QuestionBank, threshold: int = 70):
        self.bank = bank
        self.threshold = threshold

    def solve(self, question: str, options: Mapping[str, str] | None = None) -> SolveResult:
        normalized_query = normalize_text(question)
        for known_question, answers in self.bank.questions.items():
            if normalized_query == normalize_text(known_question):
                return SolveResult(question=question, answers=answers, confidence=100, match_type="精确匹配", matched_question=known_question)

        best_question = ""
        best_confidence = 0
        for known_question in self.bank.questions:
            ratio = difflib.SequenceMatcher(None, normalized_query, normalize_text(known_question)).ratio()
            confidence = int(round(ratio * 100))
            if confidence > best_confidence:
                best_confidence = confidence
                best_question = known_question

        if best_question and best_confidence >= self.threshold:
            return SolveResult(question=question, answers=self.bank.questions[best_question], confidence=best_confidence, match_type="相似度匹配", matched_question=best_question)
        return SolveResult(question=question, answers=[], confidence=best_confidence, match_type="低于阈值")
