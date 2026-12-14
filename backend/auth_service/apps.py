from django.apps import AppConfig


class AuthServiceConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "auth_service"
    verbose_name = "Auth & Tenant Service"

    def ready(self):
        # Import signals to register signal handlers
        import auth_service.signals  # noqa: F401
