import logging

from django.db import IntegrityError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def json_exception_handler(exc, context):
    """DRF's handler, plus JSON instead of an HTML page for anything it doesn't know."""
    response = exception_handler(exc, context)
    if response is not None:
        return response
    if isinstance(exc, IntegrityError):
        return Response({"detail": "This record conflicts with existing data."}, status=status.HTTP_400_BAD_REQUEST)
    logger.exception("Unhandled error in %s", context["view"].__class__.__name__)
    return Response({"detail": "Internal server error."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
