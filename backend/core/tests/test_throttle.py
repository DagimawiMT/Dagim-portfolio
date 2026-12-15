"""Tests for the contact form rate limit.

DRF stores the request history in the cache. The ``clear_throttle_cache``
fixture in conftest.py empties it before each test.
"""

import pytest
from rest_framework.test import APIClient

from core.models import ContactMessage

pytestmark = pytest.mark.django_db

VALID_MESSAGE = {
    "name": "Sara",
    "email": "sara@example.com",
    "subject": "Hello",
    "message": "I would like to talk about a project.",
}

CONTACT_URL = "/api/contact/"


@pytest.fixture
def client():
    return APIClient()


def test_first_five_contact_submissions_are_accepted(client):
    for _ in range(5):
        response = client.post(CONTACT_URL, VALID_MESSAGE, format="json")
        assert response.status_code == 201

    assert ContactMessage.objects.count() == 5


def test_sixth_contact_submission_is_throttled(client):
    for _ in range(5):
        client.post(CONTACT_URL, VALID_MESSAGE, format="json")

    response = client.post(CONTACT_URL, VALID_MESSAGE, format="json")

    assert response.status_code == 429
    assert "Request was throttled" in response.data["detail"]
    # A rejected request must not create a message.
    assert ContactMessage.objects.count() == 5


def test_rejected_submission_reports_wait_time(client):
    for _ in range(6):
        response = client.post(CONTACT_URL, VALID_MESSAGE, format="json")

    wait_seconds = int(response["Retry-After"])

    assert 0 < wait_seconds <= 3600


def test_public_get_endpoints_are_not_throttled(client):
    for _ in range(6):
        client.post(CONTACT_URL, VALID_MESSAGE, format="json")

    # The contact limit is reached, but every read endpoint still answers.
    for url in (
        "/api/health/",
        "/api/skills/",
        "/api/technologies/",
        "/api/projects/",
        "/api/projects/featured/",
        "/api/experience/",
        "/api/education/",
    ):
        for _ in range(10):
            assert client.get(url).status_code == 200


def test_invalid_submissions_count_toward_the_limit(client):
    """A visitor cannot send more attempts by making each one invalid."""
    for _ in range(5):
        client.post(CONTACT_URL, {**VALID_MESSAGE, "email": "bad"}, format="json")

    response = client.post(CONTACT_URL, VALID_MESSAGE, format="json")

    assert response.status_code == 429
    assert ContactMessage.objects.count() == 0
