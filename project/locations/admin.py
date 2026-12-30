from django import forms
from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from . import validation
from .models import Address, City, Country, Neighborhood, State
from .validation import LocationValidator


class LocationAdminForm(forms.ModelForm):
    parent_field = ""
    validator = LocationValidator()

    def clean(self):
        """Validate countries and states against the catalog and capitalize names."""
        data = super().clean()
        if data is not None:
            self.check_catalog_name(data)
        return data

    def check_catalog_name(self, data: dict) -> dict:
        """Validate the entered name when required and capitalize it."""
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
                    _("%(place)s was not found."),
                    code="place_not_found",
                    params={"place": name},
                ),
            )
        except validation.CatalogUnavailable:
            self.add_error(
                "name",
                forms.ValidationError(
                    _("The location catalog could not be consulted. Try again."),
                    code="catalog_unavailable",
                ),
            )
        else:
            data["name"] = canonical_name[0].upper() + canonical_name[1:]
        return data

    def canonical_name(self, name: str) -> str:
        """Return the name to store for the entered value."""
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
        """Return the entered city name; cities are not validated against the catalog."""
        return name


class NeighborhoodAdminForm(LocationAdminForm):
    parent_field = "city"

    class Meta:
        model = Neighborhood
        fields = ("city", "name")

    def canonical_name(self, name: str) -> str:
        """Return the entered neighborhood name; neighborhoods are not validated."""
        return name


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


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ("street", "number", "neighborhood")
    list_select_related = ("neighborhood",)
    search_fields = ("street", "number", "neighborhood__name")
