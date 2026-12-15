"""Side menu for the Jazzmin themed Django Admin.

Jazzmin renders this menu in place of Django's default app list, so every
model sits under a heading that describes it. The entries are plain data;
Jazzmin drops any entry the signed-in user may not see.
"""

from __future__ import annotations

from django.http import HttpRequest


def side_menu(request: HttpRequest) -> list:
    """Return the Admin side menu groups for this request."""
    # Imported here so Django's app registry is ready before Jazzmin loads.
    from jazzmin.menu import Group, Model

    return [
        Group(
            name="Portfolio",
            icon="fas fa-layer-group",
            items=[
                Model(model="core.project", name="Projects", icon="fas fa-diagram-project"),
                Model(model="core.technology", name="Technologies", icon="fas fa-microchip"),
                Model(model="core.skill", name="Skills", icon="fas fa-code"),
            ],
        ),
        Group(
            name="Professional Profile",
            icon="fas fa-id-badge",
            items=[
                Model(model="core.experience", name="Experience", icon="fas fa-briefcase"),
                Model(model="core.education", name="Education", icon="fas fa-graduation-cap"),
            ],
        ),
        Group(
            name="Communication",
            icon="fas fa-comments",
            items=[
                Model(model="core.contactmessage", name="Contact Messages", icon="fas fa-envelope"),
            ],
        ),
        Group(
            name="Website",
            icon="fas fa-palette",
            items=[
                Model(
                    model="core.siteappearance",
                    name="Website Appearance",
                    icon="fas fa-palette",
                ),
            ],
        ),
        Group(
            name="Access",
            icon="fas fa-shield-halved",
            items=[
                Model(model="auth.user", name="Users", icon="fas fa-user-shield"),
                Model(model="auth.group", name="Groups", icon="fas fa-users"),
            ],
        ),
    ]
