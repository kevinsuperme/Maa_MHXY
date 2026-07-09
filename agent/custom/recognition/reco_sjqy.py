try:
    from custom.common.maa_compat import AgentServer, CustomRecognition, Context
    from custom.common.ocr import join_ocr_text
    from custom.common.answering import clean_question_label
except ImportError:
    from agent.custom.common.maa_compat import AgentServer, CustomRecognition, Context
    from agent.custom.common.ocr import join_ocr_text
    from agent.custom.common.answering import clean_question_label

try:
    from utils import logger
    from utils import SendJinSan
except Exception:
    from agent.utils import logger, SendJinSan
import time

from .searchAnswer import SearchQuestions


def report_question_gap(row_data: list) -> bool:
    """Best-effort online gap reporting; never block answer automation."""
    try:
        return bool(SendJinSan.send(row_data))
    except Exception as exc:
        logger.error(f"登记在线文档异常，已跳过: {exc}")
        return False

@AgentServer.custom_recognition("reco2")
class reco2_sjqy(CustomRecognition):
    def analyze(
         self,
         context: Context,
         argv: CustomRecognition.AnalyzeArg,
     ) -> CustomRecognition.AnalyzeResult:
        logger.info("进入reco2_sjqy")
        return CustomRecognition.AnalyzeResult(box=(6,134,57,46),detail="福利")

 

@AgentServer.custom_recognition("sjqy_tiku_V2")
class sjqy_tiku_V2(CustomRecognition):

    def analyze(
         self,
         context: Context,
         argv: CustomRecognition.AnalyzeArg,
     ) -> CustomRecognition.AnalyzeResult:
        logger.info("进入三界奇缘答题agent_V2")

        i = 0
        # 未找到答案次数
        NotAnswerCount = 0
        while i < 30:
            i = i+1
            # logger.info(f"第{i}次识别三界奇缘题目")
            #识别三界奇缘题目
            image1 = context.tasker.controller.post_screencap().wait().get()
            reco_detail = context.run_recognition(
                "三界奇缘题目",
                image1,
                pipeline_override={"三界奇缘题目": {"roi" : [447,40,673,94],
                                                    "expected":[""],
                                                    "recognition": "OCR"
                                                    }
                                    }
                )
            #识别题目返回值
            # logger.info("reco_detail为：{reco_detail}")
            
            # logger.info(reco_detail.box)
            # 没有识别到题目
            if not reco_detail or not reco_detail.hit:
                # logger.info("没有识别到题目")
                logger.info(f"未在题库中搜索到答案次数:{NotAnswerCount}，请反馈开发者填充题库。")
                return CustomRecognition.AnalyzeResult(box=(0,0,0,0),detail="答题结束")
            text = clean_question_label(join_ocr_text(reco_detail.all_results))
            # 获取答案list[]
            results_value, confidence ,match_type = SearchQuestions(text)
            # 如果可信度为零，点击第一个答案
            if confidence == 0:
                # logger.info(f"题库中未找到答案，问题为:{text}.请反馈开发者填充题库")
                NotAnswerCount = NotAnswerCount + 1
                time.sleep(2)
                context.tasker.controller.post_click(500, 344).wait()
                time.sleep(3)
                continue
        
            # 识别答案位置
            # new_context = context.clone()
            # image2 = context.tasker.controller.post_screencap().wait().get()
            new_reco_detail = context.run_recognition(
                            "三界奇缘答案位置",
                            image1,
                            pipeline_override={"三界奇缘答案位置": {"roi" : [439,218,678,212],
                                                                "expected":results_value,
                                                                "recognition": "OCR"
                                                                }
                                                }
                            )
            # logger.info("new_reco_detail为：{new_reco_detail}")
            # logger.info(new_reco_detail.box)
            # 点击答案
            if new_reco_detail and new_reco_detail.hit:
                box = new_reco_detail.box  # 假设box为(x, y, w, h)
                center_x = box[0] + box[2] // 2
                center_y = box[1] + box[3] // 2 
                time.sleep(2)
                click_job = context.tasker.controller.post_click(center_x, center_y)
                click_job.wait()  # 等待点击操作完成
            
                time.sleep(2)
            else:#没找到答案，点击的一个
                time.sleep(2)
                context.tasker.controller.post_click(500, 344).wait()
                time.sleep(1)

        logger.info(f"未在题库中搜索到答案次数:{NotAnswerCount}，请反馈开发者填充题库。")
        return CustomRecognition.AnalyzeResult(box=(0,0,0,0),detail="答题结束")

@AgentServer.custom_recognition("sjqy_tiku_V3")
class sjqy_tiku_V3(CustomRecognition):

    def analyze(
         self,
         context: Context,
         argv: CustomRecognition.AnalyzeArg,
     ) -> CustomRecognition.AnalyzeResult:
        # logger.info("进入三界奇缘答题agent_V3")

        # 未找到答案次数
        NotAnswerCount = 0
        # 当第一次进入答题时，需要暂停一秒后在开始截图。
        max_hit = context.get_hit_count("活动-三界奇缘-开始答题_agent")
        if max_hit == 0:
            time.sleep(1.5)
        
        #识别三界奇缘题目
        image1 = context.tasker.controller.post_screencap().wait().get()
        reco_detail = context.run_recognition(
            "三界奇缘题目",
            image1,
            pipeline_override={"三界奇缘题目": {"roi" : [447,40,673,94],
                                                "expected":[".*"],
                                                "recognition": "OCR",
                                                "replace":[
                                                    ["味","昧"],
                                                    ["邮","邺"],
                                                    ["尺","尸"],
                                                    ["频","濒"],
                                                    ["铜","锢"]
                                                ]
                                                }
                                }
            )
        #识别题目返回值
        # logger.info("reco_detail为：{reco_detail}")
        
        # logger.info(reco_detail.box)
        # 没有识别到题目
        if not reco_detail or not reco_detail.hit:
            logger.info("没有识别到题目")
            # logger.info(f"未在题库中搜索到答案次数:{NotAnswerCount}，请反馈开发者填充题库。")
            return CustomRecognition.AnalyzeResult(box=(0,0,0,0),detail="答题结束")
        filtered_results= reco_detail.filtered_results
        text = clean_question_label(join_ocr_text(filtered_results))
        # 获取答案list[]
        results_value, confidence ,match_type = SearchQuestions(text)
        # 获取时间并格式化
        formatted = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
        # 如果可信度为零，点击第一个答案
        if confidence < 80:
            # logger.info(f"题库中未找到答案，问题为:{text}.请反馈开发者填充题库")
            # 预留接口，未在题库中找得到问题，可以把截图发送到服务器。
            # context.tasker.controller.post_screencap().wait().save("{text}.png")
            # 发送到金山文档1.识别到的问题，2.匹配度，3.题库答案，4.时间
            data_to_send = [text,confidence,results_value,formatted]
            # logger.info(f"发送到金山文档的数据为:{data_to_send}")   
            if report_question_gap(data_to_send):
                logger.info(f"[color:red]未与题库匹配。[/color]识别题目：{text}，匹配度：{confidence}，已经登记在线文档")
            else:
                logger.error(f"登记在线文档失败或未配置:{text}")
            time.sleep(2)
            context.tasker.controller.post_click(500, 344).wait()
            time.sleep(3)
            return CustomRecognition.AnalyzeResult(box=(0,0,0,0),detail="题库缺少本问题")
        elif confidence >=80 and confidence < 100:
            
            # 发送到金山文档
            data_to_send = [text,confidence,results_value,formatted]
            # logger.info(f"发送到金山文档的数据为:{data_to_send}")   
            if report_question_gap(data_to_send):
                logger.info(f"本问题与题库非100%匹配:{text},已经登记在线文档")
            else:
                logger.error(f"登记在线文档失败或未配置:{text}")
        # 识别答案位置
        # new_context = context.clone()
        # image2 = context.tasker.controller.post_screencap().wait().get()
        new_reco_detail = context.run_recognition(
                        "三界奇缘答案位置",
                        image1,
                        pipeline_override={"三界奇缘答案位置": {"roi" : [439,218,678,212],
                                                            "expected":results_value,
                                                            "recognition": "OCR"
                                                            }
                                            }
                        )
        # logger.info("new_reco_detail为：{new_reco_detail}")
        # logger.info(new_reco_detail.box)
        # 点击答案
        if new_reco_detail and new_reco_detail.hit:
            box = new_reco_detail.box  # 假设box为(x, y, w, h)
            center_x = box[0] + box[2] // 2
            center_y = box[1] + box[3] // 2 
            time.sleep(2)
            click_job = context.tasker.controller.post_click(center_x, center_y)
            click_job.wait()  # 等待点击操作完成
            # image2 = context.tasker.controller.post_screencap().wait().get()
            # logger.info(image2)
            logger.info(f"[color:blue]正确点击答案。[/color]识别题目：{text}。题库答案：{results_value}。匹配度：{confidence}。")
            time.sleep(2)
        else:#没找到答案，点击的一个
            time.sleep(2)
            context.tasker.controller.post_click(500, 344).wait()
            logger.info(f"[color:red]未在界面找到答案，点击第一个答案。[/color]识别题目：{text}。题库答案：{results_value}。匹配度：{confidence}。")
            time.sleep(1)

        # logger.info(f"未在题库中搜索到答案次数:{NotAnswerCount}，请反馈开发者填充题库。")
        return CustomRecognition.AnalyzeResult(box=(0,0,0,0),detail="答题结束")
