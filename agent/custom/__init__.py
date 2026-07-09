try:
    from .action import *
    from .recognition import *
    from .sink import *
except ModuleNotFoundError as exc:
    if exc.name != "maa":
        raise
