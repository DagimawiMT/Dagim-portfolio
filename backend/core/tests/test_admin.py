"""Tests for the Django Admin registration."""

import pytest
from django.contrib import admin as django_admin
from django.urls import reverse

from core.models import ContactMessage, Education, Experience, Project, Skill, Technology

pytestmark = pytest.mark.django_db

MODELS = (Skill, Technology, Project, Experience, Education, ContactMessage)


@pytest.fixture
def admin_client(client, django_user_model):
    """A test client logged in as a superuser."""
    user = django_user_model.objects.create_superuser(
        username="admin",
        email="admin@example.com",
        password="test-only-password-123",
    )
    client.force_login(user)
    return client


def test_all_models_are_registered_in_admin():
    for model in MODELS:
        assert model in django_admin.site._registry


def test_admin_index_loads(admin_client):
    response = admin_client.get(reverse("admin:index"))

    assert response.status_code == 200


@pytest.mark.parametrize("model", MODELS)
def test_admin_changelist_loads(admin_client, model):
    url = reverse(f"admin:{model._meta.app_label}_{model._meta.model_name}_changelist")

    response = admin_client.get(url)

    assert response.status_code == 200


@pytest.mark.parametrize("model", MODELS)
def test_admin_add_page_loads(admin_client, model):
    url = reverse(f"admin:{model._meta.app_label}_{model._meta.model_name}_add")

    response = admin_client.get(url)

    assert response.status_code == 200


def test_contact_message_is_read_only_in_admin(admin_client):
    message = ContactMessage.objects.create(
        name="Sara",
        email="sara@example.com",
        message="Hello.",
    )
    url = reverse("admin:core_contactmessage_change", args=[message.pk])

    response = admin_client.get(url)

    assert response.status_code == 200
    assert b"Hello." in response.content
