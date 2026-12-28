"""Verify the fan speed slider uses the same device state as the fan."""

from unittest.mock import MagicMock

import pytest
from homeassistant.components.number import NumberMode

from custom_components.proflame_connect_wifi.client import ProflameClient
from custom_components.proflame_connect_wifi.const import (
    DOMAIN,
    PROFLAME_COORDINATOR,
    ApiAttrs,
    OperatingMode,
)
from custom_components.proflame_connect_wifi.fan import ProflameFan
from custom_components.proflame_connect_wifi.number import (
    ProflameFanSpeed,
    ProflameFlame,
    async_setup_entry,
)


@pytest.mark.asyncio
async def test_number_setup():
    """Register both sliders with separate stable IDs."""
    coordinator = MagicMock(unique_id="abc")
    hass = MagicMock()
    hass.data = {DOMAIN: {"entry": {PROFLAME_COORDINATOR: coordinator}}}
    entities = []
    await async_setup_entry(hass, MagicMock(entry_id="entry"), entities.extend)
    flame, speed = entities
    assert isinstance(flame, ProflameFlame)
    assert flame.unique_id == "burner_abc"
    assert isinstance(speed, ProflameFanSpeed)
    assert speed.unique_id == "fan_speed_abc"
    assert speed.entity_description.translation_key == "fan_speed"
    assert speed.mode == NumberMode.SLIDER
    assert (speed.native_min_value, speed.native_max_value, speed.native_step) == (0, 6, 1)


@pytest.mark.asyncio
async def test_fan_speed_tracks_device():
    """Check every level, power-off reporting and connection availability."""
    client = ProflameClient("abc", "127.0.0.1")
    coordinator = MagicMock(client=client, last_update_success=True)
    slider = ProflameFanSpeed(coordinator)
    fan = ProflameFan(coordinator)
    assert not slider.available
    client._connected = True
    client._state[ApiAttrs.OPERATING_MODE] = OperatingMode.MANUAL
    assert slider.available
    for level in range(7):
        await slider.async_set_native_value(float(level))
        assert client._queue.get_nowait() == {ApiAttrs.FAN_SPEED: level}
        assert client._queue.empty()
        client._state[ApiAttrs.FAN_SPEED] = level
        assert slider.native_value == fan.fan_speed == level
    client._state[ApiAttrs.OPERATING_MODE] = OperatingMode.OFF
    assert slider.native_value == 0
