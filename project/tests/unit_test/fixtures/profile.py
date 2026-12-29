import pytest
from django.contrib import admin

from institutions.models import Institution
from locations.models import Address, City, Country, Neighborhood, State
from profiles.admin import SocialNetworkConfigAdmin, VariableAdmin
from profiles.models import SocialNetworkConfig, Variable
from tests.factories import (
    create_public_profile,
    create_social_network_config,
    create_social_network_instance,
    create_user,
    create_variable,
    create_variable_instance,
)


@pytest.fixture
def variable_admin() -> VariableAdmin:
    return VariableAdmin(Variable, admin.site)


@pytest.fixture
def social_network_config_admin() -> SocialNetworkConfigAdmin:
    return SocialNetworkConfigAdmin(SocialNetworkConfig, admin.site)


@pytest.fixture
def user_factory():
    return create_user


@pytest.fixture
def variable_factory():
    return create_variable


@pytest.fixture
def social_network_config_factory():
    return create_social_network_config


@pytest.fixture
def social_network_instance_factory():
    return create_social_network_instance


@pytest.fixture
def variable_instance_factory():
    return create_variable_instance


@pytest.fixture
def public_profile_factory():
    return create_public_profile


@pytest.fixture
def persisted_profile_factory(db):
    def create(username, **user_fields):
        user = create_user(username=username, **user_fields)
        user.save()
        profile = create_public_profile(user=user, public_username=username)
        profile.save()
        return profile

    return create


@pytest.fixture
def certificate_institution(db):
    country = Country.objects.create(name="Argentina")
    state = State.objects.create(name="Buenos Aires", country=country)
    city = City.objects.create(name="La Plata", state=state)
    neighborhood = Neighborhood.objects.create(name="Tolosa", city=city)
    address = Address.objects.create(
        street="Calle 50", number="123", neighborhood=neighborhood
    )
    return Institution.objects.create(
        name="Example University",
        description="A university",
        image="institutions/university.jpg",
        address=address,
    )
