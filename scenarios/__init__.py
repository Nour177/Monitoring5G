from pathlib import Path
import importlib

SCENARIO_DIR = Path(__file__).resolve().parent


def list_scenarios():
    return sorted(
        [
            path.stem
            for path in SCENARIO_DIR.glob("S*.py")
            if path.is_file() and path.name != "__init__.py"
        ]
    )


def load_scenario(scenario_id: str):
    module_name = f"{__name__}.{scenario_id}"
    return importlib.import_module(module_name)
