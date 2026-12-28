import pytest
import requests
from django.urls import reverse
from locations.admin import (
    CityAdminForm,
    CountryAdminForm,
    NeighborhoodAdminForm,
    StateAdminForm,
)
from locations.catalog import TIMEOUT
from locations.models import City, Country, Neighborhood, State

CATALOG_BASE_URL = "https://catalog.test"


@pytest.fixture
def catalog_http(mocker, settings):
    """Point the catalog at a test host and patch requests.get."""
    settings.LOCATION_CATALOG_BASE_URL = CATALOG_BASE_URL

    def response(payload, status=200):
        result = mocker.Mock(spec=requests.Response, status_code=status)
        result.json.return_value = payload
        if status >= 400:
            result.raise_for_status.side_effect = requests.HTTPError(response=result)
        return result

    get = mocker.patch("locations.catalog.requests.get")
    return get, response


def test_admin_validates_country_and_state_and_accepts_free_cities_and_neighborhoods(
    admin_client, admin_user, public_profile_factory, catalog_http
):
    """Only countries and states hit the catalog; cities and neighborhoods are stored as typed."""
    public_profile_factory(user=admin_user).save()
    get, response = catalog_http
    country_record = {"name": "Argentina", "alpha2Code": "AR"}
    state_record = {
        "name": "Ciudad Autónoma de Buenos Aires",
        "countryCode": "AR",
        "admin1Code": "07",
        "featureCode": "ADM1",
    }

    def search(url, *, params, timeout):
        assert timeout == TIMEOUT
        if url.startswith(f"{CATALOG_BASE_URL}/name/"):
            assert url.casefold().endswith("/argentina")
            return response([country_record])
        assert url == f"{CATALOG_BASE_URL}/places"
        assert params["country"] == "AR"
        assert params["class"] == "A"
        return response([state_record])

    get.side_effect = search

    result = admin_client.post(
        reverse("admin:locations_country_add"), {"name": "  argentina  "}
    )
    assert result.status_code == 302
    country = Country.objects.get(name="Argentina")

    result = admin_client.post(
        reverse("admin:locations_state_add"),
        {"name": "ciudad autónoma de buenos aires", "country": country.pk},
    )
    assert result.status_code == 302
    state = State.objects.get(
        name="Ciudad Autónoma de Buenos Aires", country_id=country.pk
    )

    result = admin_client.post(
        reverse("admin:locations_city_add"),
        {"name": "  villa inventada  ", "state": state.pk},
    )
    assert result.status_code == 302
    city = City.objects.get(name="Villa inventada", state_id=state.pk)

    result = admin_client.post(
        reverse("admin:locations_neighborhood_add"),
        {"name": "  barrio inventado  ", "city": city.pk},
    )
    assert result.status_code == 302
    assert Neighborhood.objects.get(name="Barrio inventado").city_id == city.pk
    assert get.call_count == 3


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("form_class", "parent_field"),
    [(CityAdminForm, "state"), (NeighborhoodAdminForm, "city")],
)
def test_cities_and_neighborhoods_do_not_need_the_catalog(
    catalog_http, settings, form_class, parent_field
):
    """Cities and neighborhoods are accepted even when no catalog is configured."""
    settings.LOCATION_CATALOG_BASE_URL = None
    get, _ = catalog_http
    country = Country.objects.create(name="Argentina")
    state = State.objects.create(name="Santa Fe Province", country=country)
    city = City.objects.create(name="Rosario", state=state)
    parent = state if parent_field == "state" else city

    form = form_class(
        data={"name": " Lugar no catalogado ", parent_field: parent.pk}
    )

    assert form.is_valid(), form.errors
    assert form.cleaned_data["name"] == "Lugar no catalogado"
    get.assert_not_called()


def test_admin_displays_error_and_does_not_save_missing_place(
    admin_client, admin_user, public_profile_factory, catalog_http, settings
):
    settings.STORAGES = {
        **settings.STORAGES,
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        },
    }
    public_profile_factory(user=admin_user).save()
    get, response = catalog_http
    get.return_value = response([], status=404)

    result = admin_client.post(
        reverse("admin:locations_country_add"), {"name": "Lugar inventado"}
    )

    assert result.status_code == 200
    form = result.context["adminform"].form
    assert form.errors["name"] == ["Lugar inventado no fue encontrado."]
    assert not Country.objects.exists()


@pytest.mark.parametrize("status", [200, 404])
def test_country_form_rejects_missing_or_partial_name(catalog_http, status):
    get, response = catalog_http
    get.return_value = response([{"name": "Argentina", "alpha2Code": "AR"}], status)

    form = CountryAdminForm(data={"name": "Argen"})

    assert not form.is_valid()
    assert form.errors["name"] == ["Argen no fue encontrado."]


@pytest.mark.parametrize("failure", ["timeout", "rate_limit", "invalid_response"])
def test_country_form_reports_catalog_failure_separately(catalog_http, failure):
    get, response = catalog_http
    if failure == "timeout":
        get.side_effect = requests.Timeout
    elif failure == "rate_limit":
        get.return_value = response([], status=429)
    else:
        get.return_value = response({"unexpected": "response"})

    form = CountryAdminForm(data={"name": "Argentina"})

    assert not form.is_valid()
    assert form.errors.as_data()["name"][0].code == "catalog_unavailable"


@pytest.mark.parametrize("configured", [None, ""])
def test_country_form_requires_configured_catalog_url(
    catalog_http, settings, configured
):
    """Without a configured catalog URL the form fails without calling the catalog."""
    if configured is None:
        del settings.LOCATION_CATALOG_BASE_URL
    else:
        settings.LOCATION_CATALOG_BASE_URL = configured
    get, _ = catalog_http

    form = CountryAdminForm(data={"name": "Argentina"})

    assert not form.is_valid()
    assert form.errors.as_data()["name"][0].code == "catalog_unavailable"
    get.assert_not_called()


@pytest.mark.django_db
def test_state_form_requires_the_catalog_spelling_of_the_selected_country(
    catalog_http,
):
    """A same-named province from another country does not satisfy the lookup."""
    get, response = catalog_http
    spain = Country.objects.create(name="Spain")
    get.side_effect = [
        response([{"name": "Spain", "alpha2Code": "ES"}]),
        response(
            [
                {
                    "name": "La Rioja",
                    "countryCode": "ES",
                    "admin1Code": "27",
                    "featureCode": "ADM1",
                }
            ]
        ),
    ]

    form = StateAdminForm(data={"name": "La Rioja Province", "country": spain.pk})

    assert not form.is_valid()
    assert form.errors["name"] == ["La Rioja Province no fue encontrado."]


def test_admin_keeps_same_city_name_under_its_own_country(
    admin_client, admin_user, public_profile_factory, catalog_http
):
    """Córdoba is saved once for Argentina and once for Spain, each under its own state."""
    public_profile_factory(user=admin_user).save()
    get, response = catalog_http
    countries = {
        "argentina": {"name": "Argentina", "alpha2Code": "AR"},
        "spain": {"name": "Spain", "alpha2Code": "ES"},
    }
    states = {
        "AR": {
            "name": "Córdoba Province",
            "countryCode": "AR",
            "admin1Code": "05",
            "featureCode": "ADM1",
        },
        "ES": {
            "name": "Andalusia",
            "countryCode": "ES",
            "admin1Code": "51",
            "featureCode": "ADM1",
        },
    }

    def search(url, *, params, timeout):
        """Answer country and state lookups from in-memory records."""
        if url.startswith(f"{CATALOG_BASE_URL}/name/"):
            return response([countries[url.rsplit("/", 1)[1].casefold()]])
        return response([states[params["country"]]])

    get.side_effect = search

    for country_name in ("Argentina", "Spain"):
        result = admin_client.post(
            reverse("admin:locations_country_add"), {"name": country_name}
        )
        assert result.status_code == 302

    for state_name, country_name in (
        ("Córdoba Province", "Argentina"),
        ("Andalusia", "Spain"),
    ):
        country_record = Country.objects.get(name=country_name)
        result = admin_client.post(
            reverse("admin:locations_state_add"),
            {"name": state_name, "country": country_record.pk},
        )
        assert result.status_code == 302

    ar_state = State.objects.get(name="Córdoba Province")
    es_state = State.objects.get(name="Andalusia")
    calls_after_states = get.call_count
    for state in (ar_state, es_state):
        result = admin_client.post(
            reverse("admin:locations_city_add"), {"name": "córdoba", "state": state.pk}
        )
        assert result.status_code == 302

    assert get.call_count == calls_after_states
    saved = list(
        City.objects.filter(name="Córdoba")
        .order_by("state__country__name")
        .values_list("state__country__name", "state__name", "state_id")
    )
    assert saved == [
        ("Argentina", "Córdoba Province", ar_state.pk),
        ("Spain", "Andalusia", es_state.pk),
    ]


def test_admin_shares_province_name_across_countries_with_catalog_suffix(
    admin_client, admin_user, public_profile_factory, catalog_http, settings
):
    """La Rioja needs the Argentine catalog spelling while Spain takes La Rioja."""
    settings.STORAGES = {
        **settings.STORAGES,
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"
        },
    }
    public_profile_factory(user=admin_user).save()
    get, response = catalog_http
    countries = {
        "argentina": {"name": "Argentina", "alpha2Code": "AR"},
        "spain": {"name": "Spain", "alpha2Code": "ES"},
    }
    states = {
        "AR": {
            "name": "La Rioja Province",
            "countryCode": "AR",
            "admin1Code": "12",
            "featureCode": "ADM1",
        },
        "ES": {
            "name": "La Rioja",
            "countryCode": "ES",
            "admin1Code": "27",
            "featureCode": "ADM1",
        },
    }

    def search(url, *, params, timeout):
        """Answer country and state lookups from in-memory records."""
        if url.startswith(f"{CATALOG_BASE_URL}/name/"):
            return response([countries[url.rsplit("/", 1)[1].casefold()]])
        return response([states[params["country"]]])

    get.side_effect = search

    for country_name in ("Argentina", "Spain"):
        result = admin_client.post(
            reverse("admin:locations_country_add"), {"name": country_name}
        )
        assert result.status_code == 302
    argentina = Country.objects.get(name="Argentina")
    spain = Country.objects.get(name="Spain")

    rejected = admin_client.post(
        reverse("admin:locations_state_add"),
        {"name": "La Rioja", "country": argentina.pk},
    )
    assert rejected.status_code == 200
    assert rejected.context["adminform"].form.errors["name"] == [
        "La Rioja no fue encontrado."
    ]
    assert not argentina.states.exists()

    for state_name, country in (("La Rioja Province", argentina), ("La Rioja", spain)):
        result = admin_client.post(
            reverse("admin:locations_state_add"),
            {"name": state_name, "country": country.pk},
        )
        assert result.status_code == 302

    rioja_ar = State.objects.get(name="La Rioja Province")
    rioja_es = State.objects.get(name="La Rioja")
    assert (rioja_ar.country_id, rioja_es.country_id) == (argentina.pk, spain.pk)

    for city_name, state in (("La Rioja", rioja_ar), ("Logroño", rioja_es)):
        result = admin_client.post(
            reverse("admin:locations_city_add"),
            {"name": city_name, "state": state.pk},
        )
        assert result.status_code == 302

    assert list(
        City.objects.filter(name__in=("La Rioja", "Logroño"))
        .order_by("name")
        .values_list("name", "state__country__name")
    ) == [("La Rioja", "Argentina"), ("Logroño", "Spain")]


@pytest.mark.django_db
def test_city_form_without_parent_reports_missing_field_without_catalog(
    catalog_http,
):
    """A city without a selected state fails on the parent form field only."""
    get, _ = catalog_http

    form = CityAdminForm(data={"name": "Rosario"})

    assert not form.is_valid()
    assert "state" in form.errors
    get.assert_not_called()


@pytest.mark.django_db
def test_state_form_skips_catalog_when_nothing_changed(catalog_http):
    """Saving an unchanged state name does not consult the catalog."""
    get, _ = catalog_http
    country = Country.objects.create(name="Argentina")
    state = State.objects.create(name="Santa Fe Province", country=country)

    form = StateAdminForm(
        instance=state,
        data={"country": country.pk, "name": "Santa Fe Province"},
    )

    assert form.is_valid(), form.errors
    get.assert_not_called()
