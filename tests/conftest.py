import importlib.util
import sys
from pathlib import Path

import pytest

MODULE_PATH = (
    Path(__file__).resolve().parent.parent
    / "polybar"
    / "scripts"
    / "running_apps.py"
)


def _load_running_apps():
    spec = importlib.util.spec_from_file_location("running_apps", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    # Register before executing so the module can reference itself if needed.
    sys.modules["running_apps"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def running_apps():
    return _load_running_apps()
