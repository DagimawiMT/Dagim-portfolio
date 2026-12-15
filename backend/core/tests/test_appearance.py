"""Tests for the website appearance setting."""

import pytest
from django.contrib import admin as django_admin
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.urls import reverse
from rest_framework.test import APIClient

from core.models import DEFAULT_PRIMARY_COLOR, SiteAppearance

pytestmark = pytest.mark.django_db


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def admin_client(client, django_user_model):
    """A test client logged in as a superuser."""
    user = django_user_model.objects.create_superuser(
        username="appearance-admin",
        email="appearance-admin@example.com",
        password="test-only-password-123",
    )
    client.force_login(user)
    return client


# Default and saved values


def test_default_color_is_used_when_nothing_is_saved(client):
    SiteAppearance.objects.all().delete()

    response = client.get("/api/appearance/")

    assert response.status_code == 200
    assert response.data["primary_color"] == "#2563EB"
    assert DEFAULT_PRIMARY_COLOR == "#2563EB"
    # Reading never writes a record.
    assert SiteAppearance.objects.count() == 0


def test_default_is_used_for_a_new_unsaved_record():
    SiteAppearance.objects.all().delete()

    record = SiteAppearance.load()

    assert record.pk == 1
    assert record.primary_color == DEFAULT_PRIMARY_COLOR


def test_saved_color_is_returned_by_the_api(client):
    record = SiteAppearance.load()
    record.primary_color = "#1a2b3c"
    record.save()

    response = client.get("/api/appearance/")

    assert response.status_code == 200
    assert response.data["primary_color"] == "#1A2B3C"
    assert response.data["updated_at"] is not None


# Validation


@pytest.mark.parametrize("color", ["#2563EB", "#1a2b3c", "#000000", "#FFFFFF"])
def test_valid_six_digit_colors_are_accepted(color):
    record = SiteAppearance.load()
    record.primary_color = color

    record.full_clean()
    record.save()

    assert SiteAppearance.objects.get(pk=1).primary_color == color.upper()


@pytest.mark.parametrize(
    "color",
    [
        "2563EB",  # no leading #
        "#2563E",  # five digits
        "#2563EB0",  # seven digits
        "#GGGGGG",  # not hexadecimal
        "",  # empty
        "#2563 EB",  # a space
        "blue",  # a name
        "#2563eb00",  # eight digits
    ],
)
def test_invalid_colors_are_rejected(color):
    record = SiteAppearance(primary_color=color)

    with pytest.raises(ValidationError) as error:
        record.full_clean()

    assert "primary_color" in error.value.message_dict


def test_database_column_holds_a_hex_value():
    record = SiteAppearance.load()

    assert record._meta.get_field("primary_color").max_length == 7


# Singleton behaviour


def test_saving_twice_keeps_one_record():
    first = SiteAppearance(primary_color="#111111")
    first.save()
    second = SiteAppearance(primary_color="#222222")
    second.save()

    assert SiteAppearance.objects.count() == 1
    assert SiteAppearance.load().primary_color == "#222222"


def test_creating_twice_keeps_one_record():
    SiteAppearance.objects.create(primary_color="#333333")
    SiteAppearance.objects.create(primary_color="#444444")

    assert SiteAppearance.objects.count() == 1
    assert SiteAppearance.load().primary_color == "#444444"


def test_database_rejects_a_second_row():
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            SiteAppearance.objects.bulk_create(
                [SiteAppearance(pk=2, primary_color="#555555")]
            )


def test_model_has_a_single_row_constraint():
    names = [constraint.name for constraint in SiteAppearance._meta.constraints]

    assert "siteappearance_single_row" in names


# Public API permissions


def test_public_api_needs_no_login(client):
    response = client.get("/api/appearance/")

    assert response.status_code == 200
    assert set(response.data) == {"primary_color", "updated_at"}


def test_public_api_rejects_writes(client):
    url = "/api/appearance/"

    assert client.post(url, {"primary_color": "#000000"}).status_code == 405
    assert client.put(url, {"primary_color": "#000000"}).status_code == 405
    assert client.patch(url, {"primary_color": "#000000"}).status_code == 405
    assert client.delete(url).status_code == 405


def test_a_rejected_write_does_not_change_the_color(client):
    before = SiteAppearance.load().primary_color

    client.patch("/api/appearance/", {"primary_color": "#000000"})

    assert SiteAppearance.load().primary_color == before


# Admin


def test_admin_registers_the_appearance_model():
    assert SiteAppearance in django_admin.site._registry


def test_admin_change_page_loads(admin_client):
    url = reverse("admin:core_siteappearance_change", args=[1])

    response = admin_client.get(url)

    assert response.status_code == 200
    assert b"primary_color" in response.content


def test_admin_changelist_opens_the_single_record(admin_client):
    response = admin_client.get(reverse("admin:core_siteappearance_changelist"))

    assert response.status_code == 302
    assert response["Location"] == reverse("admin:core_siteappearance_change", args=[1])


def test_admin_cannot_add_a_second_record(admin_client):
    assert SiteAppearance.objects.count() == 1

    response = admin_client.get(reverse("admin:core_siteappearance_add"))

    assert response.status_code == 403


def test_admin_can_save_a_new_color(admin_client):
    url = reverse("admin:core_siteappearance_change", args=[1])

    response = admin_client.post(url, {"primary_color": "#0F766E"}, follow=True)

    assert response.status_code == 200
    assert SiteAppearance.load().primary_color == "#0F766E"


def test_admin_rejects_an_invalid_color(admin_client):
    url = reverse("admin:core_siteappearance_change", args=[1])

    response = admin_client.post(url, {"primary_color": "#GGGGGG"})

    assert response.status_code == 200
    assert b"Enter a six-digit hexadecimal color" in response.content
    assert SiteAppearance.load().primary_color == "#2563EB"
