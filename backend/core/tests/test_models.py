"""Tests for the portfolio content models."""

import datetime

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from core.models import ContactMessage, Education, Experience, Project, Skill, Technology

pytestmark = pytest.mark.django_db


def make_skill(**kwargs) -> Skill:
    data = {"name": "React", "category": Skill.Category.FRONTEND}
    data.update(kwargs)
    return Skill.objects.create(**data)


def make_experience(**kwargs) -> Experience:
    """Build an unsaved Experience, so validation can be tested."""
    data = {
        "organization": "Example Ltd",
        "position": "Developer",
        "start_date": datetime.date(2024, 1, 1),
    }
    data.update(kwargs)
    return Experience(**data)


# Skill


def test_skill_string_representation():
    assert str(make_skill()) == "React"


def test_skill_defaults():
    skill = make_skill()

    assert skill.display_order == 0
    assert skill.is_active is True
    assert skill.proficiency is None


def test_skill_name_is_unique_per_category():
    make_skill(name="Django", category=Skill.Category.BACKEND)
    # The same name in another category is allowed.
    make_skill(name="Django", category=Skill.Category.TOOLS)

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            make_skill(name="Django", category=Skill.Category.BACKEND)


def test_skills_are_ordered_by_display_order():
    make_skill(name="Second", display_order=2)
    make_skill(name="First", display_order=1)

    assert [skill.name for skill in Skill.objects.all()] == ["First", "Second"]


# Project


def test_project_string_representation_and_defaults():
    project = Project.objects.create(
        title="Portfolio",
        slug="portfolio",
        short_description="My site.",
        full_description="Long text.",
    )

    assert str(project) == "Portfolio"
    assert project.is_featured is False
    assert project.is_active is True
    assert project.created_at is not None
    assert project.updated_at is not None


def test_project_slug_must_be_unique():
    Project.objects.create(
        title="One",
        slug="same-slug",
        short_description="A",
        full_description="B",
    )

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            Project.objects.create(
                title="Two",
                slug="same-slug",
                short_description="A",
                full_description="B",
            )


def test_project_technologies_relation():
    project = Project.objects.create(
        title="Portfolio",
        slug="portfolio",
        short_description="My site.",
        full_description="Long text.",
    )
    react = Technology.objects.create(name="React")
    postgres = Technology.objects.create(name="PostgreSQL")

    project.technologies.set([react, postgres])

    assert str(react) == "React"
    assert project.technologies.count() == 2
    assert [tech.name for tech in project.technologies.all()] == ["PostgreSQL", "React"]
    assert project in react.projects.all()


# Experience


def test_experience_string_representation():
    experience = make_experience(organization="Acme", position="Backend Developer")

    assert str(experience) == "Backend Developer at Acme"


def test_current_experience_accepts_empty_end_date():
    experience = make_experience(is_current=True, end_date=None)

    experience.full_clean()  # no exception
    experience.save()
    assert Experience.objects.filter(pk=experience.pk).exists()


def test_current_experience_rejects_end_date():
    experience = make_experience(
        is_current=True,
        end_date=datetime.date(2025, 1, 1),
    )

    with pytest.raises(ValidationError) as error:
        experience.full_clean()

    assert "end_date" in error.value.message_dict


def test_finished_experience_requires_end_date():
    experience = make_experience(is_current=False, end_date=None)

    with pytest.raises(ValidationError) as error:
        experience.full_clean()

    assert "end_date" in error.value.message_dict


def test_experience_end_date_cannot_be_before_start_date():
    experience = make_experience(
        start_date=datetime.date(2024, 6, 1),
        end_date=datetime.date(2024, 1, 1),
    )

    with pytest.raises(ValidationError) as error:
        experience.full_clean()

    assert "end_date" in error.value.message_dict


def test_database_rejects_end_date_before_start_date():
    experience = make_experience(
        start_date=datetime.date(2024, 6, 1),
        end_date=datetime.date(2024, 1, 1),
    )

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            experience.save()


def test_database_rejects_current_experience_with_end_date():
    experience = make_experience(
        is_current=True,
        end_date=datetime.date(2025, 1, 1),
    )

    with pytest.raises(IntegrityError):
        with transaction.atomic():
            experience.save()


# Education


def test_education_string_representation():
    education = Education.objects.create(
        institution="Addis Ababa University",
        qualification="BSc in Computer Science",
    )

    assert str(education) == "BSc in Computer Science at Addis Ababa University"
    assert education.is_active is True


def test_education_end_date_cannot_be_before_start_date():
    education = Education(
        institution="Some College",
        qualification="Diploma",
        start_date=datetime.date(2024, 6, 1),
        end_date=datetime.date(2024, 1, 1),
    )

    with pytest.raises(ValidationError):
        education.full_clean()


# ContactMessage


def test_contact_message_string_representation_and_defaults():
    message = ContactMessage.objects.create(
        name="Sara",
        email="sara@example.com",
        message="Hello.",
    )

    assert str(message) == "Sara <sara@example.com>"
    assert message.is_read is False
    assert message.created_at is not None
    assert message.subject == ""


def test_contact_messages_are_newest_first():
    old = ContactMessage.objects.create(name="A", email="a@example.com", message="1")
    new = ContactMessage.objects.create(name="B", email="b@example.com", message="2")

    assert list(ContactMessage.objects.all()) == [new, old]
