"""Standardized API response format for all endpoints."""

from rest_framework.response import Response
from rest_framework import status


def api_success(data=None, message=None, http_status=status.HTTP_200_OK):
    """
    Return a standardized success response.

    Format: {"success": true, "data": ..., "message": "..."}
    """
    body = {"success": True, "data": data}
    if message:
        body["message"] = message
    return Response(body, status=http_status)


def api_created(data=None, message="Created successfully"):
    """Return a 201 created response."""
    return api_success(data, message, status.HTTP_201_CREATED)


def api_error(message="An error occurred", errors=None, http_status=status.HTTP_400_BAD_REQUEST):
    """
    Return a standardized error response.

    Format: {"success": false, "error": "...", "errors": {...}}
    """
    body = {"success": False, "error": message}
    if errors:
        body["errors"] = errors
    return Response(body, status=http_status)


def api_no_content():
    """Return a 204 no content response."""
    return Response(status=status.HTTP_204_NO_CONTENT)
