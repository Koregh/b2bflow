import pytest

from src.core.config import Config


BASE_ENV = {
    "SUPABASE_URL": "https://example.supabase.co",
    "SUPABASE_KEY": "anon-key",
    "SUPABASE_TABLE": "contacts",
    "ZAPI_INSTANCE_ID": "inst-123",
    "ZAPI_TOKEN": "tok-abc",
    "ZAPI_CLIENT_TOKEN": "client-tok",
}


def test_valid_config_loads(monkeypatch):
    for k, v in BASE_ENV.items():
        monkeypatch.setenv(k, v)

    config = Config.from_env()
    assert config.supabase_url == "https://example.supabase.co"
    assert config.max_contacts == 3  # default


def test_missing_required_raises(monkeypatch):
    for k, v in BASE_ENV.items():
        monkeypatch.setenv(k, v)
    monkeypatch.delenv("ZAPI_TOKEN", raising=False)

    with pytest.raises(EnvironmentError, match="ZAPI_TOKEN"):
        Config.from_env()


def test_defaults_applied(monkeypatch):
    for k, v in BASE_ENV.items():
        monkeypatch.setenv(k, v)
    monkeypatch.delenv("SUPABASE_TABLE", raising=False)

    config = Config.from_env()
    assert config.supabase_table == "contacts"
