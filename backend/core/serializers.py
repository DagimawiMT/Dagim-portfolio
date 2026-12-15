"""Serializers that turn portfolio models into JSON for the frontend.

The public API is read-only for portfolio content. The only write endpoint is
the contact form, and its serializer exposes just the four fields a visitor
needs to send.
"""

from rest_framework import serializers

from .models import (
    ContactMessage,
    Education,
    Experience,
    Project,
    SiteAppearance,
    Skill,
    Technology,
)


class TechnologySerializer(serializers.ModelSerializer):
    """The name of a technology, e.g. "React"."""

    class Meta:
        model = Technology
        fields = ("id", "name")


class SkillSerializer(serializers.ModelSerializer):
    """A skill, with readable labels for the frontend filters."""

    category_label = serializers.CharField(source="get_category_display", read_only=True)
    proficiency_label = serializers.CharField(
        source="get_proficiency_display", read_only=True
    )

    class Meta:
        model = Skill
        fields = (
            "id",
            "name",
            "category",
            "category_label",
            "proficiency",
            "proficiency_label",
            "display_order",
        )


class ProjectListSerializer(serializers.ModelSerializer):
    """A project as it appears in the project grid: short and cheap to read."""

    technologies = serializers.SlugRelatedField(
        many=True, read_only=True, slug_field="name"
    )

    class Meta:
        model = Project
        fields = (
            "title",
            "slug",
            "short_description",
            "technologies",
            "github_url",
            "live_demo_url",
            "image",
            "is_featured",
        )


class ProjectDetailSerializer(ProjectListSerializer):
    """One project, with the full description and the dates."""

    class Meta(ProjectListSerializer.Meta):
        fields = ProjectListSerializer.Meta.fields + (
            "full_description",
            "created_at",
            "updated_at",
        )


class ExperienceSerializer(serializers.ModelSerializer):
    """A job or other work experience."""

    employment_type_label = serializers.CharField(
        source="get_employment_type_display", read_only=True
    )

    class Meta:
        model = Experience
        fields = (
            "id",
            "organization",
            "position",
            "employment_type",
            "employment_type_label",
            "location",
            "start_date",
            "end_date",
            "is_current",
            "description",
            "display_order",
        )


class EducationSerializer(serializers.ModelSerializer):
    """A degree, diploma, or course."""

    class Meta:
        model = Education
        fields = (
            "id",
            "institution",
            "qualification",
            "field_of_study",
            "start_date",
            "end_date",
            "description",
            "display_order",
        )


class SiteAppearanceSerializer(serializers.ModelSerializer):
    """The appearance settings the public site reads. Read-only."""

    class Meta:
        model = SiteAppearance
        fields = ("primary_color", "updated_at")
        read_only_fields = ("primary_color", "updated_at")


class ContactMessageSerializer(serializers.ModelSerializer):
    """The contact form.

    ``is_read`` and ``created_at`` are set by the server, so they are not
    fields here. A visitor cannot send them, and a visitor cannot read them.
    """

    name = serializers.CharField(max_length=150)
    # EmailField rejects an empty value and a value without a valid address.
    email = serializers.EmailField(max_length=254)
    subject = serializers.CharField(max_length=200, required=False, allow_blank=True)
    message = serializers.CharField(min_length=10, max_length=5000)

    class Meta:
        model = ContactMessage
        fields = ("name", "email", "subject", "message")
