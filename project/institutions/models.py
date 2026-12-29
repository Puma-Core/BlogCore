from django.db import models
from locations.models import Address


class Institution(models.Model):
    name = models.CharField(max_length=150)
    description = models.TextField()
    image = models.ImageField(upload_to="institutions/")
    address = models.ForeignKey(
        Address, on_delete=models.PROTECT, related_name="institutions"
    )

    def __str__(self) -> str:
        return self.name


class Certificate(models.Model):
    title = models.CharField(max_length=150)
    is_self_reported = models.BooleanField(default=False, editable=False)
    institution = models.ForeignKey(
        Institution, on_delete=models.PROTECT, related_name="certificates"
    )
    person = models.ForeignKey(
        "profiles.PublicProfile", on_delete=models.PROTECT, related_name="certificates"
    )
