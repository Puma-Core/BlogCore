from django.db import models


class Country(models.Model):
    name = models.CharField(max_length=150)

    def __str__(self) -> str:
        return self.name


class State(models.Model):
    name = models.CharField(max_length=150)
    country = models.ForeignKey(
        Country, on_delete=models.PROTECT, related_name="states"
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("country", "name"), name="unique_state_name_per_country"
            ),
        ]

    def __str__(self) -> str:
        return self.name


class City(models.Model):
    name = models.CharField(max_length=150)
    state = models.ForeignKey(State, on_delete=models.PROTECT, related_name="cities")

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("state", "name"), name="unique_city_name_per_state"
            ),
        ]

    def __str__(self) -> str:
        return self.name


class Neighborhood(models.Model):
    name = models.CharField(max_length=150)
    city = models.ForeignKey(
        City, on_delete=models.PROTECT, related_name="neighborhoods"
    )

    def __str__(self) -> str:
        return self.name


class Address(models.Model):
    street = models.CharField(max_length=255)
    number = models.CharField(max_length=32)
    apartment = models.CharField(blank=True, max_length=32)
    floor = models.CharField(blank=True, max_length=32)
    neighborhood = models.ForeignKey(
        Neighborhood, on_delete=models.PROTECT, related_name="addresses"
    )

    def __str__(self) -> str:
        return f"{self.street} {self.number}"
