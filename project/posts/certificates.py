from django.db import models

from institutions.models import Certificate, publicly_titled_certificates


def public_certificates() -> models.QuerySet[Certificate]:
    return publicly_titled_certificates().select_related("institution").order_by("pk")
