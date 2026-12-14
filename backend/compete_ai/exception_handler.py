"""Custom DRF exception handler that wraps all errors in standardized format."""

from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        errors = response.data
        detail = errors.get("detail", str(exc)) if isinstance(errors, dict) else str(exc)

        response.data = {
            "success": False,
            "error": detail,
            "errors": errors,
        }

    return response
