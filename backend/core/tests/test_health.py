"""Tests for the health-check endpoint.

These tests use the real Django database (PostgreSQL). pytest-django creates a
temporary test database, so the configured role must be able to create databases.
"""

import pytest
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


@pytest.fixture
def client():
    return APIClient()


def test_health_check_returns_service_status(client):
    response = client.get("/api/health/")

    assert response.status_code == 200
    assert response.data["status"] == "ok"
    assert response.data["service"] == "portfolio-backend"


def test_health_check_reports_database_available(client):
    response = client.get("/api/health/")

    # "ok" means the database answered the SELECT 1 probe.
    assert response.data["database"] == "ok"
