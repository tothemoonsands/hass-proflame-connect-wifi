"""Run explicitly against modern Home Assistant without legacy test mocks."""

from importlib import import_module
from pathlib import Path

from homeassistant.const import UnitOfTemperature


def test_runtime_imports():
    """Import every integration module against real Home Assistant APIs."""
    package = "custom_components.proflame_connect_wifi"
    directory = Path(__file__).resolve().parents[1] / "custom_components" / "proflame_connect_wifi"
    import_module(package)
    for module in directory.glob("*.py"):
        if module.stem != "__init__":
            import_module(f"{package}.{module.stem}")
    for name in ("client", "climate"):
        assert import_module(f"{package}.{name}").UnitOfTemperature is UnitOfTemperature
