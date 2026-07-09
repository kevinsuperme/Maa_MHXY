try:
    from maa.agent.agent_server import AgentServer
    from maa.custom_recognition import CustomRecognition
    from maa.context import Context
except ModuleNotFoundError:
    class _DummyAgentServer:
        @staticmethod
        def custom_recognition(_name):
            def decorator(cls):
                return cls
            return decorator
    class _DummyCustomRecognition:
        class AnalyzeArg:
            pass
        class AnalyzeResult:
            def __init__(self, box=(0, 0, 0, 0), detail=""):
                self.box = box
                self.detail = detail
    AgentServer = _DummyAgentServer
    CustomRecognition = _DummyCustomRecognition
    Context = object

try:
    from utils import logger
except Exception:
    import logging
    logger = logging.getLogger(__name__)

try:
    from custom.common.parsing import parse_int_or_none, parse_vitality_current
except ImportError:
    from agent.custom.common.parsing import parse_int_or_none, parse_vitality_current


@AgentServer.custom_recognition("OCRNum")
class OCRNum(CustomRecognition):
    def analyze(
         self,
         context: Context,
         argv: CustomRecognition.AnalyzeArg,
     ) -> CustomRecognition.AnalyzeResult:
        """
        获取活跃度并判断
        """
        logger.info("OCRNum")
        image1 = context.tasker.controller.post_screencap().wait().get()
        recoNum = context.run_recognition(
            "识别活跃度",
            image1,
            pipeline_override={
                "识别活跃度": {"roi": [305, 586, 862, 70],
                              "expected": [""],
                              "recognition": "OCR"
                            }
                }
            )
        logger.info(f"识别结果: {recoNum}")
        if not recoNum or not recoNum.hit:
            logger.info("没有识别到活跃度")
            return CustomRecognition.AnalyzeResult(box=(0, 0, 0, 0), detail="没有识别到活跃度")
        for res in recoNum.all_results:
            num = parse_int_or_none(res.text)
            if num is None:
                logger.warning(f"识别活跃度错误: {res.text}")
                continue
            logger.info(f"活跃度为: {num}")
            if num >= 50:
                context.run_task("活动-运镖-点击日常活动")
                return CustomRecognition.AnalyzeResult(box=(0, 0, 0, 0), detail="活跃度大于50")
            context.run_task("panduan_zhujiemian")
            return CustomRecognition.AnalyzeResult(box=(0, 0, 0, 0), detail="活跃度小于50,任务结束")
        return CustomRecognition.AnalyzeResult(box=(0, 0, 0, 0), detail="识别活跃度错误")

    convert_to_int = staticmethod(parse_int_or_none)


@AgentServer.custom_recognition("OCRVitality")
class OCRVitality(CustomRecognition):
    def analyze(
         self,
         context: Context,
         argv: CustomRecognition.AnalyzeArg,
     ) -> CustomRecognition.AnalyzeResult:
        """
        识别活力，并判断点击打工次数
        "recommended roi" : [380,103,542,46]
        """
        logger.info("进入识别活力agnet")
        image1 = context.tasker.controller.post_screencap().wait().get()
        recoNum = context.run_recognition(
            "识别活力",
            image1,
            pipeline_override={
                "识别活力": {"roi": [380, 103, 542, 46],
                              "expected": [""],
                              "recognition": "OCR"
                            }
                }
            )
        if not recoNum or not recoNum.hit:
            logger.info("没有识别到活力")
            return CustomRecognition.AnalyzeResult(box=(0, 0, 0, 0), detail="没有识别到活力")
        for res in recoNum.all_results:
            huoli = parse_vitality_current(res.text)
            if huoli is None:
                logger.warning(f"识别活力格式错误: {res.text}")
                continue
            logger.info(f"活力为: {huoli}")
            num = huoli // 100
            if num == 0:
                logger.info("活力不足，无需打工")
                return CustomRecognition.AnalyzeResult(box=(0, 0, 0, 0), detail="活力不足，无需打工")
            for _ in range(num):
                context.run_task("点击打工")
        return CustomRecognition.AnalyzeResult(box=(0, 0, 0, 0), detail="活力打工完成")
