from __future__ import annotations

import time
from typing import Mapping

try:
    from custom.common.answering import (
        ChoiceQuestion,
        build_choice_prompt,
        build_openai_payload,
        extract_openai_message,
        parse_ai_choice,
    )
    from custom.common.maa_compat import AgentServer, CustomRecognition, Context
    from custom.common.network import safe_post_json
    from custom.common.ocr import join_ocr_text
except ImportError:
    from agent.custom.common.answering import (
        ChoiceQuestion,
        build_choice_prompt,
        build_openai_payload,
        extract_openai_message,
        parse_ai_choice,
    )
    from agent.custom.common.maa_compat import AgentServer, CustomRecognition, Context
    from agent.custom.common.network import safe_post_json
    from agent.custom.common.ocr import join_ocr_text

try:
    from utils import logger
except Exception:
    from agent.utils import logger

try:  # optional integration
    from zai import ZhipuAiClient
except Exception:  # pragma: no cover - depends on optional user env
    ZhipuAiClient = None


QUESTION_ROI = [511, 186, 602, 107]
OPTION_ROIS = {
    "A": [509, 306, 269, 91],
    "B": [825, 304, 270, 95],
    "C": [506, 408, 268, 88],
    "D": [831, 404, 265, 96],
}


def _safe_attach(context: Context, node_name: str) -> dict:
    try:
        data = context.get_node_data(node_name)
        attach = data.get("attach", {}) if isinstance(data, dict) else {}
        return attach if isinstance(attach, dict) else {}
    except Exception as exc:
        logger.error(f"读取节点参数失败: {node_name}, {exc}")
        return {}


def _recognize_text(context: Context, image, name: str, roi: list[int]) -> str:
    detail = context.run_recognition(
        name,
        image,
        pipeline_override={name: {"roi": roi, "expected": [""], "recognition": "OCR"}},
    )
    if not detail or not getattr(detail, "hit", False):
        return ""
    return join_ocr_text(getattr(detail, "all_results", []))


def capture_choice_question(context: Context) -> ChoiceQuestion | None:
    image = context.tasker.controller.post_screencap().wait().get()
    question = _recognize_text(context, image, "科举乡试题目", QUESTION_ROI)
    if not question:
        return None
    options = {key: _recognize_text(context, image, f"科举乡试答案{key.lower()}", roi) for key, roi in OPTION_ROIS.items()}
    return ChoiceQuestion(text=question, options=options)


def choose_with_openai_compatible(
    question: ChoiceQuestion,
    *,
    url: str,
    api_key: str,
    model: str,
    timeout: float = 12,
):
    if not url or not api_key or not model:
        return parse_ai_choice("AI配置缺失", question)
    result = safe_post_json(
        url,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
        payload=build_openai_payload(question, model),
        timeout=timeout,
    )
    if not result.ok:
        return parse_ai_choice(result.error, question)
    return parse_ai_choice(extract_openai_message(result.data), question)


def choose_with_zhipu(question: ChoiceQuestion, api_key: str):
    if not api_key or ZhipuAiClient is None:
        return parse_ai_choice("智谱配置缺失", question)
    try:
        client = ZhipuAiClient(api_key=api_key)
        response = client.chat.completions.create(
            model="GLM-4-Flash-250414",
            messages=[{"role": "user", "content": build_choice_prompt(question)}],
        )
        content = response.choices[0].message.content.strip()
    except Exception as exc:
        content = f"智谱调用失败: {exc}"
    return parse_ai_choice(content, question)


def click_choice(context: Context, choice: str, question: ChoiceQuestion, detail: str) -> None:
    box = OPTION_ROIS.get(choice.upper(), OPTION_ROIS["A"])
    center_x = box[0] + box[2] // 2
    center_y = box[1] + box[3] // 2
    time.sleep(2)
    context.clone().tasker.controller.post_click(center_x, center_y).wait()
    logger.info(f"AI返回答案：{detail}。点击选项：{choice}。识别题目：{question.text}，识别答案列表：{dict(question.options)}")
    time.sleep(2)


@AgentServer.custom_recognition("AIAnswer")
class AIAnswer(CustomRecognition):
    def analyze(
        self,
        context: Context,
        argv: CustomRecognition.AnalyzeArg,
    ) -> CustomRecognition.AnalyzeResult:
        question = capture_choice_question(context)
        if question is None:
            return CustomRecognition.AnalyzeResult(box=(0, 0, 0, 0), detail="答题结束")

        attach = _safe_attach(context, "活动-科举乡试-开始答题API")
        decision = choose_with_openai_compatible(
            question,
            url=str(attach.get("url") or ""),
            api_key=str(attach.get("apikey") or ""),
            model=str(attach.get("model") or ""),
        )
        click_choice(context, decision.choice, question, decision.raw or decision.reason)
        return CustomRecognition.AnalyzeResult(box=(0, 0, 0, 0), detail="ai答题完成")


@AgentServer.custom_recognition("zhipu")
class zhipu(CustomRecognition):
    def analyze(
        self,
        context: Context,
        argv: CustomRecognition.AnalyzeArg,
    ) -> CustomRecognition.AnalyzeResult:
        logger.info("进入zhipu")
        question = capture_choice_question(context)
        if question is None:
            return CustomRecognition.AnalyzeResult(box=(0, 0, 0, 0), detail="答题结束")

        attach = _safe_attach(context, "活动-科举乡试-开始答题agent-智谱")
        decision = choose_with_zhipu(question, str(attach.get("apikey") or ""))
        click_choice(context, decision.choice, question, decision.raw or decision.reason)
        return CustomRecognition.AnalyzeResult(box=(0, 0, 0, 0), detail="ai答题完成")


__all__ = [
    "AIAnswer",
    "zhipu",
    "capture_choice_question",
    "choose_with_openai_compatible",
    "choose_with_zhipu",
    "click_choice",
]
