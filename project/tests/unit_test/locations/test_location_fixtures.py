from pathlib import Path

import pytest
from django.core.management import call_command
from locations.models import City, Country, Neighborhood, State

LOCAL_SEED = Path(__file__).resolve().parents[3] / "fixtures" / "local_seed.json"


@pytest.fixture
def loaded_seed(db):
    """Load the project seed fixture into the test database."""
    call_command("loaddata", str(LOCAL_SEED), verbosity=0)


def test_local_seed_loads_locations_with_local_parent_ids(loaded_seed):
    """Seed locations keep catalog names and parent links by local ID."""
    assert list(Country.objects.order_by("pk").values_list("name", flat=True)) == [
        "Argentina",
        "Uruguay",
        "Spain",
        "Bolivia (Plurinational State of)",
    ]
    assert list(
        State.objects.order_by("pk").values_list("name", "country__name")
    ) == [
        ("Ciudad Autónoma de Buenos Aires", "Argentina"),
        ("Córdoba Province", "Argentina"),
        ("Santa Fe Province", "Argentina"),
        ("Departamento de Montevideo", "Uruguay"),
        ("Andalusia", "Spain"),
        ("Departamento de Santa Cruz", "Bolivia (Plurinational State of)"),
        ("La Rioja Province", "Argentina"),
        ("La Rioja", "Spain"),
    ]
    assert list(City.objects.order_by("pk").values_list("name", "state__name")) == [
        ("Buenos Aires", "Ciudad Autónoma de Buenos Aires"),
        ("Córdoba", "Córdoba Province"),
        ("Rosario", "Santa Fe Province"),
        ("Montevideo", "Departamento de Montevideo"),
        ("Córdoba", "Andalusia"),
        ("Santa Cruz de la Sierra", "Departamento de Santa Cruz"),
        ("La Rioja", "La Rioja Province"),
        ("Logroño", "La Rioja"),
    ]
    assert list(
        Neighborhood.objects.order_by("pk").values_list("name", "city__name")
    ) == [
        ("Palermo", "Buenos Aires"),
        ("Belgrano", "Buenos Aires"),
        ("Caballito", "Buenos Aires"),
        ("Alta Córdoba", "Córdoba"),
        ("Pocitos", "Montevideo"),
        ("Cordón", "Montevideo"),
        ("Centro", "Montevideo"),
        ("Parque Rodó", "Montevideo"),
    ]


def test_local_seed_locations_are_reloadable_and_capitalized(loaded_seed):
    """Reloading the seed keeps counts stable and names capitalized."""
    call_command("loaddata", str(LOCAL_SEED), verbosity=0)

    assert Country.objects.count() == 4
    assert State.objects.count() == 8
    assert City.objects.count() == 8
    assert Neighborhood.objects.count() == 8
    for model in (Country, State, City, Neighborhood):
        for name in model.objects.values_list("name", flat=True):
            assert name[:1].isupper()


def test_local_seed_shares_province_name_across_countries(loaded_seed):
    """La Rioja exists as an Argentine province and a Spanish state."""
    assert sorted(
        State.objects.filter(name__contains="La Rioja").values_list(
            "name", "country__name"
        )
    ) == [("La Rioja", "Spain"), ("La Rioja Province", "Argentina")]


def test_local_seed_shares_city_name_across_countries(loaded_seed):
    """Córdoba exists as a city of Argentina and of Spain."""
    assert sorted(
        City.objects.filter(name="Córdoba").values_list(
            "state__country__name", "state__name"
        )
    ) == [
        ("Argentina", "Córdoba Province"),
        ("Spain", "Andalusia"),
    ]
