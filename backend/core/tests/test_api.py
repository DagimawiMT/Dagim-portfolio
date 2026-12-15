"""Tests for the public REST API.

Every test uses the real PostgreSQL test database that pytest-django creates.
"""

import datetime

import pytest
from rest_framework.test import APIClient

from core.models import (
    ContactMessage,
    Education,
    Experience,
    Project,
    Skill,
    Technology,
)

pytestmark = pytest.mark.django_db


@pytest.fixture
def client():
    return APIClient()


def make_project(**kwargs) -> Project:
    data = {
        "title": "Portfolio",
        "slug": "portfolio",
        "short_description": "My site.",
        "full_description": "The long story.",
    }
    data.update(kwargs)
    return Project.objects.create(**data)


def make_experience(**kwargs) -> Experience:
    data = {
        "organization": "Example Ltd",
        "position": "Developer",
        "start_date": datetime.date(2024, 1, 1),
        "end_date": datetime.date(2024, 12, 31),
    }
    data.update(kwargs)
    return Experience.objects.create(**data)


def make_education(**kwargs) -> Education:
    data = {
        "institution": "Example University",
        "qualification": "BSc in Computer Science",
    }
    data.update(kwargs)
    return Education.objects.create(**data)


VALID_MESSAGE = {
    "name": "Sara",
    "email": "sara@example.com",
    "subject": "Hello",
    "message": "I would like to talk about a project.",
}


# Skills


def test_skill_list_returns_active_skills(client):
    Skill.objects.create(name="React", category=Skill.Category.FRONTEND, display_order=2)
    Skill.objects.create(
        name="Django",
        category=Skill.Category.BACKEND,
        proficiency=Skill.Proficiency.ADVANCED,
        display_order=1,
    )
    Skill.objects.create(name="Old", is_active=False)

    response = client.get("/api/skills/")

    assert response.status_code == 200
    assert [skill["name"] for skill in response.data] == ["Django", "React"]
    assert response.data[0]["category"] == "backend"
    assert response.data[0]["category_label"] == "Backend"
    assert response.data[0]["proficiency_label"] == "Advanced"
    assert set(response.data[0]) == {
        "id",
        "name",
        "category",
        "category_label",
        "proficiency",
        "proficiency_label",
        "display_order",
    }


def test_skill_list_is_empty_without_content(client):
    response = client.get("/api/skills/")

    assert response.status_code == 200
    assert response.data == []


# Technologies


def test_technology_list_only_includes_technologies_of_active_projects(client):
    active = make_project()
    inactive = make_project(slug="hidden", is_active=False)
    react = Technology.objects.create(name="React")
    django = Technology.objects.create(name="Django")
    unused = Technology.objects.create(name="Unused")
    active.technologies.set([react, django])
    inactive.technologies.set([unused])

    response = client.get("/api/technologies/")

    assert response.status_code == 200
    assert [tech["name"] for tech in response.data] == ["Django", "React"]
    assert "Unused" not in [tech["name"] for tech in response.data]


def test_technology_list_does_not_repeat_a_shared_technology(client):
    first = make_project(slug="first")
    second = make_project(slug="second")
    react = Technology.objects.create(name="React")
    first.technologies.set([react])
    second.technologies.set([react])

    response = client.get("/api/technologies/")

    assert response.status_code == 200
    assert response.data == [{"id": react.id, "name": "React"}]


# Projects


def test_project_list_returns_active_projects_only(client):
    make_project(title="Second", slug="second", display_order=2)
    make_project(title="First", slug="first", display_order=1)
    make_project(title="Hidden", slug="hidden", is_active=False)

    response = client.get("/api/projects/")

    assert response.status_code == 200
    assert [project["slug"] for project in response.data] == ["first", "second"]
    assert "full_description" not in response.data[0]
    assert "is_active" not in response.data[0]


def test_project_list_shows_technology_names(client):
    project = make_project()
    project.technologies.set(
        [Technology.objects.create(name="React"), Technology.objects.create(name="Django")]
    )

    response = client.get("/api/projects/")

    assert response.data[0]["technologies"] == ["Django", "React"]


def test_featured_project_list_returns_only_featured_active_projects(client):
    make_project(title="Featured", slug="featured-project", is_featured=True)
    make_project(title="Normal", slug="normal")
    make_project(
        title="Hidden featured",
        slug="hidden-featured",
        is_featured=True,
        is_active=False,
    )

    response = client.get("/api/projects/featured/")

    assert response.status_code == 200
    assert [project["slug"] for project in response.data] == ["featured-project"]


def test_project_detail_returns_full_project(client):
    project = make_project()
    project.technologies.set([Technology.objects.create(name="Django")])

    response = client.get("/api/projects/portfolio/")

    assert response.status_code == 200
    assert response.data["slug"] == "portfolio"
    assert response.data["full_description"] == "The long story."
    assert response.data["technologies"] == ["Django"]
    assert response.data["created_at"] is not None


def test_project_detail_hides_inactive_project(client):
    make_project(slug="hidden", is_active=False)

    response = client.get("/api/projects/hidden/")

    assert response.status_code == 404


def test_project_detail_returns_404_for_unknown_slug(client):
    response = client.get("/api/projects/does-not-exist/")

    assert response.status_code == 404


# Experience and education


def test_experience_list_returns_active_entries_in_order(client):
    make_experience(position="Second", display_order=2)
    make_experience(position="First", display_order=1)
    make_experience(position="Hidden", display_order=0, is_active=False)

    response = client.get("/api/experience/")

    assert response.status_code == 200
    assert [item["position"] for item in response.data] == ["First", "Second"]
    assert response.data[0]["employment_type_label"] == ""


def test_education_list_returns_active_entries(client):
    make_education(qualification="Second", display_order=2)
    make_education(qualification="First", display_order=1)
    make_education(qualification="Hidden", is_active=False)

    response = client.get("/api/education/")

    assert response.status_code == 200
    assert [item["qualification"] for item in response.data] == ["First", "Second"]


# Contact form


def test_contact_message_is_created(client):
    response = client.post("/api/contact/", VALID_MESSAGE, format="json")

    assert response.status_code == 201
    assert ContactMessage.objects.count() == 1
    message = ContactMessage.objects.get()
    assert message.name == "Sara"
    assert message.email == "sara@example.com"
    assert message.subject == "Hello"
    assert message.is_read is False


def test_contact_message_ignores_administrative_fields(client):
    payload = {**VALID_MESSAGE, "is_read": True, "created_at": "2000-01-01T00:00:00Z"}

    response = client.post("/api/contact/", payload, format="json")

    assert response.status_code == 201
    assert ContactMessage.objects.get().is_read is False


def test_contact_message_subject_is_optional(client):
    payload = {key: value for key, value in VALID_MESSAGE.items() if key != "subject"}

    response = client.post("/api/contact/", payload, format="json")

    assert response.status_code == 201
    assert ContactMessage.objects.get().subject == ""


def test_contact_message_response_hides_stored_fields(client):
    response = client.post("/api/contact/", VALID_MESSAGE, format="json")

    assert set(response.data) == {"name", "email", "subject", "message"}


@pytest.mark.parametrize(
    "field, value",
    [
        ("name", ""),
        ("email", ""),
        ("email", "not-an-email"),
        ("message", ""),
        ("message", "short"),
    ],
)
def test_contact_message_rejects_invalid_values(client, field, value):
    payload = {**VALID_MESSAGE, field: value}

    response = client.post("/api/contact/", payload, format="json")

    assert response.status_code == 400
    assert field in response.data
    assert ContactMessage.objects.count() == 0


def test_contact_message_rejects_missing_fields(client):
    response = client.post("/api/contact/", {}, format="json")

    assert response.status_code == 400
    assert set(response.data) == {"name", "email", "message"}


def test_contact_message_rejects_values_that_are_too_long(client):
    payload = {
        **VALID_MESSAGE,
        "name": "a" * 151,
        "subject": "b" * 201,
        "message": "c" * 5001,
    }

    response = client.post("/api/contact/", payload, format="json")

    assert response.status_code == 400
    assert set(response.data) == {"name", "subject", "message"}
    assert ContactMessage.objects.count() == 0


# Public write restrictions


@pytest.mark.parametrize(
    "url",
    [
        "/api/skills/",
        "/api/technologies/",
        "/api/projects/",
        "/api/projects/featured/",
        "/api/experience/",
        "/api/education/",
    ],
)
def test_content_endpoints_reject_writes(client, url):
    assert client.post(url, {}, format="json").status_code == 405
    assert client.put(url, {}, format="json").status_code == 405
    assert client.patch(url, {}, format="json").status_code == 405
    assert client.delete(url).status_code == 405


def test_project_detail_rejects_writes(client):
    make_project()

    url = "/api/projects/portfolio/"

    assert client.post(url, {}, format="json").status_code == 405
    assert client.put(url, {}, format="json").status_code == 405
    assert client.delete(url).status_code == 405


def test_contact_endpoint_does_not_list_messages(client):
    ContactMessage.objects.create(
        name="Sara",
        email="sara@example.com",
        message="Hello.",
    )

    response = client.get("/api/contact/")

    assert response.status_code == 405
    assert ContactMessage.objects.count() == 1


def test_health_check_still_answers(client):
    response = client.get("/api/health/")

    assert response.status_code == 200
    assert response.data == {
        "status": "ok",
        "service": "portfolio-backend",
        "database": "ok",
    }
