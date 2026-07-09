try:
    from .searchAnswer import SearchQuestions
    from .reco_sjqy import *
    from .searchAnswer import *
    from .ocrNum import *
    from .AIAnswer import *
except ModuleNotFoundError as exc:
    if exc.name != "maa":
        raise
