"""View package exports loaded only when a view is explicitly requested."""

from importlib import import_module

_VIEW_MODULES = {
    "Home": "home",
    "Scripts": "scripts",
    "Settings": "settings",
}

__all__ = ["Home", "Scripts", "Settings"]


def __getattr__(name: str) -> type[object]:
    module_name = _VIEW_MODULES.get(name)
    if module_name is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module = import_module(f".{module_name}", __name__)
    view_class = getattr(module, name)
    globals()[name] = view_class
    return view_class
