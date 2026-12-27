"""Tests for production configuration validation.

These tests change environment variables and module values in memory only.
They do not connect to a database.
"""

import pytest

import config.settings as project_settings

VALID_SECRET_KEY = "a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2"


@pytest.fixture
def valid_production_env(monkeypatch):
    """Set a valid production environment in os.environ and module values."""
    monkeypatch.setenv("DJANGO_SECRET_KEY", VALID_SECRET_KEY)
    monkeypatch.setenv("DJANGO_ALLOWED_HOSTS", "portfolio.onrender.com")
    monkeypatch.setenv("CORS_ALLOWED_ORIGINS", "https://portfolio.vercel.app")
    monkeypatch.setenv("CSRF_TRUSTED_ORIGINS", "https://portfolio.onrender.com")
    monkeypatch.setenv("POSTGRES_PASSWORD", "real-db-password-123")
    monkeypatch.setattr(project_settings, "ALLOWED_HOSTS", ["portfolio.onrender.com"])


def test_valid_production_configuration_has_no_errors(valid_production_env):
    assert project_settings.production_config_errors() == []


def test_missing_secret_key_is_reported(valid_production_env, monkeypatch):
    monkeypatch.delenv("DJANGO_SECRET_KEY")

    errors = project_settings.production_config_errors()

    assert any("DJANGO_SECRET_KEY is missing" in error for error in errors)


def test_placeholder_secret_key_is_reported(valid_production_env, monkeypatch):
    placeholder = "replace-me-with-a-long-random-string-for-testing-only-1234567890"
    monkeypatch.setenv("DJANGO_SECRET_KEY", placeholder)

    errors = project_settings.production_config_errors()

    assert any("DJANGO_SECRET_KEY is unsafe for production" in error for error in errors)
    assert all(placeholder not in error for error in errors)


def test_missing_database_password_is_reported(valid_production_env, monkeypatch):
    monkeypatch.delenv("POSTGRES_PASSWORD")

    errors = project_settings.production_config_errors()

    assert any("POSTGRES_PASSWORD is missing" in error for error in errors)


@pytest.mark.parametrize(
    "placeholder",
    ["replace-me", "change-me", "your-password", "placeholder", "PLACEHOLDER"],
)
def test_placeholder_database_password_is_reported(
    valid_production_env, monkeypatch, placeholder
):
    monkeypatch.setenv("POSTGRES_PASSWORD", placeholder)

    errors = project_settings.production_config_errors()

    assert (
        "POSTGRES_PASSWORD looks like a placeholder. Use the real database password."
        in errors
    )
    assert all(f"'{placeholder}'" not in error for error in errors)


def test_invalid_cors_origin_is_reported(valid_production_env, monkeypatch):
    monkeypatch.setenv(
        "CORS_ALLOWED_ORIGINS", "https://portfolio.vercel.app,portfolio.vercel.app"
    )

    errors = project_settings.production_config_errors()

    assert any(
        "CORS_ALLOWED_ORIGINS entry 'portfolio.vercel.app' is invalid" in error
        for error in errors
    )


def test_missing_allowed_hosts_is_reported(valid_production_env, monkeypatch):
    monkeypatch.delenv("DJANGO_ALLOWED_HOSTS")
    monkeypatch.setattr(project_settings, "ALLOWED_HOSTS", [])

    errors = project_settings.production_config_errors()

    assert any("DJANGO_ALLOWED_HOSTS is missing" in error for error in errors)
