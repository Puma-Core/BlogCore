import pytest
from django.db import connection
from django.db.migrations.executor import MigrationExecutor


@pytest.mark.django_db(transaction=True)
def test_existing_certificate_survives_title_and_provenance_migration(
    persisted_profile_factory, certificate_institution
):
    previous = [("institutions", "0002_certificate")]
    target = [("institutions", "0003_certificate_title_and_provenance")]
    profile = persisted_profile_factory("legacy-holder")
    executor = MigrationExecutor(connection)
    latest = executor.loader.graph.leaf_nodes()
    try:
        executor.migrate(previous)
        old_apps = executor.loader.project_state(previous).apps
        legacy = old_apps.get_model("institutions", "Certificate").objects.create(
            person_id=profile.pk, institution_id=certificate_institution.pk,
        )

        new_apps = MigrationExecutor(connection).migrate(target).apps
        certificates = new_apps.get_model("institutions", "Certificate").objects
        assert list(certificates.values_list(
            "pk", "person_id", "institution_id", "title", "is_self_reported",
        )) == [(legacy.pk, profile.pk, certificate_institution.pk, "", False)]
    finally:
        MigrationExecutor(connection).migrate(latest)
