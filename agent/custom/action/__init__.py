from importlib import import_module


for _module in ("sanjieqiyuan", "count", "returnOCR", "NodeSuccessNum"):
    try:
        import_module(f"{__name__}.{_module}")
    except ModuleNotFoundError as exc:
        if exc.name != "maa":
            raise
