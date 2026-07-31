import importlib
import sys


def _clear_smart_sorter_modules() -> None:
    for name in list(sys.modules):
        if name == "smart_sorter" or name.startswith("smart_sorter."):
            sys.modules.pop(name, None)


def test_root_import_does_not_import_geometry():
    _clear_smart_sorter_modules()
    importlib.import_module("smart_sorter")
    assert "smart_sorter.geometry.io" not in sys.modules


def test_simulation_import_is_lightweight():
    _clear_smart_sorter_modules()
    importlib.import_module("smart_sorter.simulation")
    assert "smart_sorter.geometry.io" not in sys.modules
