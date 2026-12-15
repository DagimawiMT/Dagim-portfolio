"""Django Admin setup for the portfolio content."""

from django import forms
from django.contrib import admin
from django.http import HttpResponseRedirect
from django.urls import reverse

from .models import (
    ContactMessage,
    Education,
    Experience,
    Project,
    SiteAppearance,
    Skill,
    Technology,
)


class SiteAppearanceForm(forms.ModelForm):
    """The brand colour as a colour picker, with the hex value still editable."""

    class Meta:
        model = SiteAppearance
        fields = ("primary_color",)
        widgets = {"primary_color": forms.TextInput(attrs={"type": "color"})}


@admin.register(SiteAppearance)
class SiteAppearanceAdmin(admin.ModelAdmin):
    """Edit the one global appearance record.

    There is no list to add to: when the record exists, the change form opens
    straight away and the record cannot be deleted, so a second one cannot be
    made by accident.
    """

    form = SiteAppearanceForm
    fieldsets = (
        (
            None,
            {
                "fields": ("primary_color",),
                "description": "Used for buttons, links and other accent details on the public site.",
            },
        ),
        ("History", {"fields": ("updated_at",)}),
    )
    readonly_fields = ("updated_at",)
    list_display = ("primary_color", "updated_at")

    def has_add_permission(self, request):
        return not SiteAppearance.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        """Open the single record instead of a one-row list."""
        record = SiteAppearance.objects.filter(pk=1).first()
        if record is None:
            return super().changelist_view(request, extra_context)
        url = reverse("admin:core_siteappearance_change", args=[record.pk])
        return HttpResponseRedirect(url)


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "proficiency", "display_order", "is_active")
    list_editable = ("display_order", "is_active")
    list_filter = ("category", "is_active")
    search_fields = ("name",)
    ordering = ("display_order", "name")


@admin.register(Technology)
class TechnologyAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    ordering = ("name",)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "slug",
        "is_featured",
        "display_order",
        "is_active",
        "updated_at",
    )
    list_editable = ("is_featured", "display_order", "is_active")
    list_filter = ("is_featured", "is_active", "technologies")
    search_fields = ("title", "short_description", "technologies__name")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("technologies",)
    readonly_fields = ("created_at", "updated_at")
    ordering = ("display_order", "-created_at")
    fieldsets = (
        (None, {"fields": ("title", "slug", "short_description", "full_description")}),
        ("Links and image", {"fields": ("technologies", "github_url", "live_demo_url", "image")}),
        ("Visibility", {"fields": ("is_featured", "display_order", "is_active")}),
        ("Dates", {"fields": ("created_at", "updated_at")}),
    )


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = (
        "position",
        "organization",
        "employment_type",
        "start_date",
        "end_date",
        "is_current",
        "display_order",
        "is_active",
    )
    list_editable = ("display_order", "is_active")
    list_filter = ("is_current", "employment_type", "is_active")
    search_fields = ("position", "organization", "description")
    ordering = ("display_order", "-start_date")
    fieldsets = (
        (None, {"fields": ("position", "organization", "employment_type", "location")}),
        ("Dates", {"fields": ("start_date", "end_date", "is_current")}),
        ("Details", {"fields": ("description", "display_order", "is_active")}),
    )


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = (
        "qualification",
        "institution",
        "field_of_study",
        "start_date",
        "end_date",
        "display_order",
        "is_active",
    )
    list_editable = ("display_order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("institution", "qualification", "field_of_study", "description")
    ordering = ("display_order", "-end_date")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "subject", "created_at", "is_read")
    list_filter = ("is_read", "created_at")
    search_fields = ("name", "email", "subject", "message")
    date_hierarchy = "created_at"
    readonly_fields = ("name", "email", "subject", "message", "created_at")
    ordering = ("-created_at",)
    actions = ("mark_as_read", "mark_as_unread")

    @admin.action(description="Mark selected messages as read")
    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)

    @admin.action(description="Mark selected messages as unread")
    def mark_as_unread(self, request, queryset):
        queryset.update(is_read=False)
