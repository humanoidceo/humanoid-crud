from .registry import register, router, _registry as registry  # noqa: F401

__version__ = "0.1.0"


def __getattr__(name):
    # `humanoid_crud.urls` must be evaluated lazily, not at import time —
    # otherwise it gets cached empty before any register() calls happen.
    # This module-level __getattr__ (PEP 562) makes `import humanoid_crud;
    # humanoid_crud.urls` always reflect the router's *current* state.
    if name == "urls":
        return router.urls
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
