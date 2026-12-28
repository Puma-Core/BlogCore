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

    def __str__(self) -> str:
        return self.name


class City(models.Model):
    name = models.CharField(max_length=150)
    state = models.ForeignKey(State, on_delete=models.PROTECT, related_name="cities")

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
    neighborhood = models.ForeignKey(
        Neighborhood, on_delete=models.PROTECT, related_name="addresses"
    )
    street = models.CharField(max_length=255)
    apartment = models.CharField(max_length=32, blank=True)
    floor = models.CharField(max_length=32, blank=True)

    def __str__(self) -> str:
        return self.street
