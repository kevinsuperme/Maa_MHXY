from dataclasses import dataclass

try:
    from custom.common.maa_compat import AgentServer, CustomAction, Context
    from custom.common.runtime import coerce_int, parse_action_param
except ImportError:
    from agent.custom.common.maa_compat import AgentServer, CustomAction, Context
    from agent.custom.common.runtime import coerce_int, parse_action_param

try:
    from utils import logger
    from utils import LocalStorage
except Exception:
    from agent.utils import logger, LocalStorage


@dataclass(frozen=True)
class CountDecision:
    finished: bool
    next_count: int
    action: str


def build_loop_count_decision(current_count, target_count, next_task: str, loop_node: str) -> CountDecision:
    count_value = coerce_int(current_count, default=0)
    target_value = coerce_int(target_count, default=0)
    if count_value < target_value:
        return CountDecision(finished=False, next_count=count_value + 1, action=loop_node)
    return CountDecision(finished=True, next_count=count_value, action=next_task)


def build_global_count_decision(raw_count, params: dict) -> CountDecision:
    return build_loop_count_decision(
        raw_count,
        params.get("target_count", 0),
        str(params.get("nextTask", "")),
        str(params.get("LoopNode", "")),
    )

@AgentServer.custom_action("count")
class count(CustomAction):
    """
    自定义计数器
    "custom_action_param": {
            "count": 0,
            "target_count": 4,
            "nextTask": "panduan_zhujiemian",
            "LoopNode": "背包向上滑动1"
        }
        count: 当前次数
        target_count: 目标次数
        nextTask: 完成目标次数后，执行下一任务节点
        LoopNode: 循环节点名称
    """
    def run(
        self,
        context: Context,
        argv: CustomAction.RunArg,
    ) -> CustomAction.RunResult:
        logger.info("进入count")

        argv_dict: dict = parse_action_param(argv.custom_action_param)
        if not argv_dict:
            return CustomAction.RunResult(success=True)
    
        # 获取自定义参数
        count = coerce_int(argv_dict.get("count", 0), default=0)
        target_count = coerce_int(argv_dict.get("target_count", 0), default=0)
        next_task = argv_dict.get("nextTask", "")
        loop_node = argv_dict.get("LoopNode", "")
        #当前次数小于目标次数时，增加计数并执行的任务
        while count < target_count:
            count = coerce_int(argv_dict.get("count", 0), default=0)
            # logger.info(f"当前计数: {count}, 目标计数: {target_count}")
            # 计数未达标时：递增计数并执行备用节点
            new_count = count + 1
            argv_dict["count"] = new_count
            # 保存更新后的参数
            context.override_pipeline(
                {argv.node_name: {"custom_action_param": argv_dict}}
            )
            context.run_task(loop_node)
            
        # 达到目标次数时，执行下一任务节点
        logger.info(f"计数已达标，执行下一任务: {next_task}")
        context.run_task(next_task)

        return CustomAction.RunResult(success=True)

@AgentServer.custom_action("countGlobal")
class countGlobal(CustomAction):
    """全局计数器
    "custom_action_param": {
            "target_count": 4,
            "nextTask": "panduan_zhujiemian",
            "LoopNode": "背包向上滑动1"
        }
        target_count: 目标次数，必须
        nextTask: 完成目标次数后，执行下一任务节点 ，必须
        LoopNode: 未达到目标次数，可执行节点，非必须
    """
    def run(
        self,
        context: Context,
        argv: CustomAction.RunArg,
    ) -> CustomAction.RunResult:
        logger.info("进入countGlobal")

        # 获取自定义参数
        argv_dict: dict = parse_action_param(argv.custom_action_param)
        if not argv_dict:
            return CustomAction.RunResult(success=True)
        # 获取全局本地参数

        raw_count = LocalStorage.get("task", "global_count")
        decision = build_global_count_decision(raw_count, argv_dict)
        target_count = coerce_int(argv_dict.get("target_count", 0), default=0)
        if not decision.finished:
            logger.info(f"当前计数: {coerce_int(raw_count, default=0)}, 目标计数: {target_count}")
            LocalStorage.set("task","global_count",decision.next_count)
            # LocalStorage.write(loc_count)
            #在本次循环需要执行的动作
            if decision.action:
                context.run_action(decision.action)
            return CustomAction.RunResult(success=True)

        # 达到目标次数时，执行下一任务节点
        logger.info(f"计数已达标，执行下一任务: {decision.action}")
        LocalStorage.set("task","global_count",0)
        if decision.action:
            context.run_task(decision.action)

        return CustomAction.RunResult(success=True)


@AgentServer.custom_action("countZG")
class countZG(CustomAction):
    """
    自定义计数器
    "custom_action_param": {
            "count": 0,
            "target_count": 4,
            "nextTask": "panduan_zhujiemian",
            "LoopNode": "背包向上滑动1"
        }
        count: 当前次数
        target_count: 目标次数
        nextTask: 完成目标次数后，执行下一任务节点
        LoopNode: 循环节点名称
    """
    def run(
        self,
        context: Context,
        argv: CustomAction.RunArg,
    ) -> CustomAction.RunResult:
        logger.info("进入countZG")

        argv_dict: dict = parse_action_param(argv.custom_action_param)
        if not argv_dict:
            return CustomAction.RunResult(success=True)
        
       # 获取传参节点target_count数据
        data1: dict = context.get_node_data("抓鬼轮数")['action']['param']['custom_action_param']['target_count']
        logger.info(f"抓鬼目标轮数: {data1}")
        target_count = coerce_int(data1, default=0)
        
        # 获取自定义参数
        count = coerce_int(argv_dict.get("count", 0), default=0)
        # target_count = argv_dict.get("target_count", 0)
        next_task = argv_dict.get("nextTask", "")
        loop_node = argv_dict.get("LoopNode", "")
        #当前次数小于目标次数时，增加计数并执行的任务
        while count < target_count:
            count = coerce_int(argv_dict.get("count", 0), default=0)
            logger.info(f"当前计数: {count}, 目标计数: {target_count}")
            # 计数未达标时：递增计数并执行备用节点
            new_count = count + 1
            argv_dict["count"] = new_count
            # 保存更新后的参数
            context.override_pipeline(
                {argv.node_name: {"custom_action_param": argv_dict}}
            )
            context.run_task(loop_node)
            return CustomAction.RunResult(success=True)
        # 达到目标次数时，执行下一任务节点
        logger.info(f"计数已达标，执行下一任务: {next_task}")
        context.run_task(next_task)
        
        return CustomAction.RunResult(success=True)
