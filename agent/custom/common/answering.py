"""Shared helpers for local-bank and AI-backed choice answering."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable, Mapping

try:
    from custom.common.question_solver import extract_choice_letter, normalize_text
except ImportError:
    from agent.custom.common.question_solver import extract_choice_letter, normalize_text


QUESTION_PROGRESS_RE = re.compile(r"第\d+题[:：]?|[（(]\d+/\d+[）)]")


@dataclass(frozen=True)
class ChoiceQuestion:
    text: str
    options: Mapping[str, str]

    @property
    def valid_options(self) -> dict[str, str]:
        return {str(key).upper(): str(value).strip() for key, value in self.options.items() if str(value).strip()}


@dataclass(frozen=True)
class AnswerDecision:
    choice: str
    reason: str
    fallback: bool = False
    raw: str = ""


def clean_question_label(text: str) -> str:
    return QUESTION_PROGRESS_RE.sub("", str(text)).strip()


def build_choice_prompt(question: ChoiceQuestion) -> str:
    prompt = f"问题：{question.text}\n"
    prompt += "请从以下选项中选择一个最正确的答案，并只返回选项字母。\n"
    for key, value in question.valid_options.items():
        prompt += f"{key}: {value}\n"
    return prompt


def parse_ai_choice(response_text: str | None, question: ChoiceQuestion, fallback_choice: str | None = None) -> AnswerDecision:
    valid = question.valid_options
    choice = extract_choice_letter(response_text, valid.keys())
    if choice:
        return AnswerDecision(choice=choice, reason="ai_response", fallback=False, raw=str(response_text or ""))
    fallback = (fallback_choice or next(iter(valid.keys()), "")).upper()
    return AnswerDecision(choice=fallback, reason="fallback", fallback=True, raw=str(response_text or ""))


def _iter_answer_texts(answers: Iterable[str] | str) -> list[str]:
    if isinstance(answers, str):
        quoted = re.findall(r'"([^"]+)"', answers)
        if quoted:
            return [item.strip() for item in quoted if item.strip()]
        return [part.strip().strip('"') for part in re.split(r"[,，、]", answers) if part.strip()]
    return [str(item).strip().strip('"') for item in answers if str(item).strip()]


def choose_option_by_answers(options: Mapping[str, str], answers: Iterable[str] | str) -> AnswerDecision:
    valid = ChoiceQuestion(text="", options=options).valid_options
    normalized_answers = {normalize_text(answer) for answer in _iter_answer_texts(answers)}
    for key, value in valid.items():
        if normalize_text(value) in normalized_answers:
            return AnswerDecision(choice=key, reason="local_bank", fallback=False)
    return AnswerDecision(choice=next(iter(valid.keys()), ""), reason="fallback", fallback=True)


def build_openai_payload(question: ChoiceQuestion, model: str) -> dict:
    return {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": build_choice_prompt(question)},
        ],
        "thinking": {"type": "disabled"},
        "temperature": 0.2,
        "max_tokens": 10,
        "stream": False,
    }


def extract_openai_message(data: object) -> str:
    try:
        return str(data["choices"][0]["message"]["content"])  # type: ignore[index]
    except Exception:
        return ""


__all__ = [
    "AnswerDecision",
    "ChoiceQuestion",
    "build_choice_prompt",
    "build_openai_payload",
    "choose_option_by_answers",
    "clean_question_label",
    "extract_openai_message",
    "parse_ai_choice",
]
