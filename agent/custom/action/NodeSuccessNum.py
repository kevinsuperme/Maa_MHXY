try:
    from custom.common.maa_compat import AgentServer, CustomAction, Context
    from custom.common.runtime import coerce_int
except ImportError:
    from agent.custom.common.maa_compat import AgentServer, CustomAction, Context
    from agent.custom.common.runtime import coerce_int

try:
    from utils import logger
    from utils import LocalStorage
except Exception:
    from agent.utils import logger, LocalStorage


def increment_node_success_count(storage: dict) -> int:
    section = storage.setdefault("node_success", {})
    next_num = coerce_int(section.get("num"), default=0) + 1
    section["num"] = next_num
    return next_num

@AgentServer.custom_action("input_node_success_num")
class input_node_success_num(CustomAction):
    """
   统计节点成功次数
    """
    def run(
        self,
        context: Context,
        argv: CustomAction.RunArg,
    ) -> CustomAction.RunResult:
        # 获取次数，缺失/损坏时从0开始
        num = coerce_int(LocalStorage.get("node_success", "num"), default=0) + 1
        # 保存次数
        LocalStorage.set("node_success", "num", num)
        
        return CustomAction.RunResult(success=True)

@AgentServer.custom_action("output_node_success_num")
class output_node_success_num(CustomAction):
    """
   输出节点成功次数
    """
    def run(
        self,
        context: Context,
        argv: CustomAction.RunArg,
    ) -> CustomAction.RunResult:
       
        # 获取次数参数
        num = coerce_int(LocalStorage.get("node_success", "num"), default=0)
        # 输出次数
        logger.info(f"运行次数: {num}")
        # 重置次数
        LocalStorage.set("node_success", "num", 0)
        
        return CustomAction.RunResult(success=True)
