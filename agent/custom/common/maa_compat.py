"""Compatibility shims for importing custom modules outside MaaFramework.

The real runtime provides ``maa.agent.agent_server.AgentServer`` plus custom
action/recognition base classes. Unit tests and local planning tools do not
need a live Maa runtime, so these light stubs keep pure helper code importable
and make stability regressions testable.
"""
from __future__ import annotations

from dataclasses import dataclass


try:  # pragma: no cover - exercised only in Maa runtime
    from maa.agent.agent_server import AgentServer  # type: ignore
    from maa.custom_action import CustomAction  # type: ignore
    from maa.custom_recognition import CustomRecognition  # type: ignore
    from maa.context import Context  # type: ignore
except ModuleNotFoundError:  # pragma: no cover - behavior verified via imports
    class _DummyAgentServer:
        @staticmethod
        def custom_action(_name: str):
            def decorator(cls):
                return cls

            return decorator

        @staticmethod
        def custom_recognition(_name: str):
            def decorator(cls):
                return cls

            return decorator

    class _DummyCustomAction:
        class RunArg:
            custom_action_param = "{}"
            node_name = ""

        @dataclass
        class RunResult:
            success: bool = True

    class _DummyCustomRecognition:
        class AnalyzeArg:
            pass

        @dataclass
        class AnalyzeResult:
            box: tuple[int, int, int, int] = (0, 0, 0, 0)
            detail: str = ""

    AgentServer = _DummyAgentServer
    CustomAction = _DummyCustomAction
    CustomRecognition = _DummyCustomRecognition
    Context = object


__all__ = ["AgentServer", "CustomAction", "CustomRecognition", "Context"]
