from pathlib import Path

import pytest
import requests
from django.core.management import call_command

from locations.validation import LocationValidator

CATALOG_BASE_URL = "https://catalog.test"
LOCAL_SEED = Path(__file__).resolve().parents[3] / "fixtures" / "local_seed.json"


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


@pytest.fixture
def validator() -> LocationValidator:
    """Return the location validator under test."""
    return LocationValidator()


@pytest.fixture
def loaded_seed(db):
    """Load the project seed fixture into the test database."""
    call_command("loaddata", str(LOCAL_SEED), verbosity=0)
