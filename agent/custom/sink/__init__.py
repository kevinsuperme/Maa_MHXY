try:
    from .aspect_ratio import AspectRatioChecker  # noqa: F401
except ModuleNotFoundError as exc:
    if exc.name != "maa":
        raise

# 取消渲染模式检查器
# from .render_mode_checker import MuMuRenderChecker
