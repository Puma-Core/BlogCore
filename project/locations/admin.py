from typing import ClassVar

from django import forms
from django.contrib import admin
from django.utils.functional import Promise
from django.utils.translation import gettext_lazy as _

from . import validation
from .models import City, Country, Neighborhood, State
from .validation import LocationValidator


class LocationAdminForm(forms.ModelForm):
    parent_field = ""
    validator = LocationValidator()

    def clean(self):
        """Store the canonical catalog spelling of new or renamed places."""
        data = super().clean()
        if data is not None:
            self.check_catalog_name(data)
        return data

    def check_catalog_name(self, data: dict) -> dict:
        """Validate the entered name against the catalog and capitalize it."""
        name = data.get("name")
        if not name or (self.parent_field and self.parent_field not in data):
            return data
        if not self.instance._state.adding and not self.has_changed():
            return data

        name = " ".join(name.split())
        try:
            canonical_name = self.canonical_name(name)
        except validation.PlaceNotFound:
            self.add_error(
                "name",
                forms.ValidationError(
                    _("%(place)s no fue encontrado."),
                    code="place_not_found",
                    params={"place": name},
                ),
            )
        except validation.CatalogUnavailable:
            self.add_error(
                "name",
                forms.ValidationError(
                    _("No se pudo consultar el catálogo de lugares. Intenta de nuevo."),
                    code="catalog_unavailable",
                ),
            )
        else:
            data["name"] = canonical_name[0].upper() + canonical_name[1:]
        return data

    def canonical_name(self, name: str) -> str:
        """Return the catalog spelling of the entered name."""
        raise NotImplementedError


class CountryAdminForm(LocationAdminForm):
    class Meta:
        model = Country
        fields = ("name",)

    def canonical_name(self, name: str) -> str:
        """Return the catalog spelling of a country."""
        return self.validator.country_name(name)


class StateAdminForm(LocationAdminForm):
    parent_field = "country"

    class Meta:
        model = State
        fields = ("country", "name")

    def canonical_name(self, name: str) -> str:
        """Return the catalog spelling of a state inside the selected country."""
        return self.validator.state_name(self.cleaned_data["country"], name)


class CityAdminForm(LocationAdminForm):
    parent_field = "state"

    class Meta:
        model = City
        fields = ("state", "name")

    def canonical_name(self, name: str) -> str:
        """Return the catalog spelling of a city inside the selected state."""
        return self.validator.city_name(self.cleaned_data["state"], name)


class NeighborhoodAdminForm(LocationAdminForm):
    parent_field = "city"

    class Meta:
        model = Neighborhood
        fields = ("city", "name")
        help_texts: ClassVar[dict[str, Promise]] = {
            "name": _(
                "El catálogo verifica el barrio en la provincia de la ciudad seleccionada."
            ),
        }

    def canonical_name(self, name: str) -> str:
        """Return the catalog spelling of a neighborhood inside the selected city."""
        return self.validator.neighborhood_name(self.cleaned_data["city"], name)


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    form = CountryAdminForm
    search_fields = ("name",)


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    form = StateAdminForm
    list_display = ("name", "country")
    list_select_related = ("country",)
    search_fields = ("name", "country__name")


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    form = CityAdminForm
    list_display = ("name", "state")
    list_select_related = ("state",)
    search_fields = ("name", "state__name", "state__country__name")


@admin.register(Neighborhood)
class NeighborhoodAdmin(admin.ModelAdmin):
    form = NeighborhoodAdminForm
    list_display = ("name", "city")
    list_select_related = ("city",)
    search_fields = ("name", "city__name", "city__state__name")
