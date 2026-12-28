"""Test the config-entry-only setup declaration."""

from custom_components.proflame_connect_wifi import CONFIG_SCHEMA, DOMAIN


def test_config_schema_without_yaml_setup(caplog):
    """Leave unrelated YAML alone."""
    config = {"homeassistant": {}}
    assert CONFIG_SCHEMA(config) == config
    assert not caplog.records


def test_config_schema_reports_yaml_setup(caplog, monkeypatch):
    """Report unsupported YAML setup for this integration."""
    monkeypatch.setattr(
        "homeassistant.helpers.issue_registry.async_create_issue",
        lambda *args, **kwargs: None,
    )
    CONFIG_SCHEMA({DOMAIN: {}})
    assert f"{DOMAIN} integration does not support YAML setup" in caplog.text
