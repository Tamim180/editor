import importlib
import pkgutil


def load():
    found = []
    for info in pkgutil.iter_modules(__path__):
        if not info.name.startswith("_"):
            found.append(importlib.import_module(f"{__name__}.{info.name}").PRESET)
    found.sort(key=lambda p: (p.get("order", 1000), p["code"]))
    return {p["code"]: p for p in found}


PRESETS = load()
