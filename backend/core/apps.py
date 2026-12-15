from django.apps import AppConfig


class CoreConfig(AppConfig):
    name = 'core'

    def ready(self):
        """Point the Admin index page at the portfolio dashboard template."""
        from django.contrib import admin

        admin.site.index_template = "admin/dashboard.html"
