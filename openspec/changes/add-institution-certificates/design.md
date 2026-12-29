## Context

`Institution` represents a certificate issuer. `PublicProfile` represents the recipient; certificate creation does not create a new profile or account.

## Goals / Non-Goals

**Goals:** Let Django Admin users with the add-certificate permission create a record with exactly one issuer and one recipient.

**Non-Goals:** Certificate rendering, downloads, public endpoints, and new person or account creation.

## Decisions

- Use required foreign keys from `Certificate` to `Institution` and `PublicProfile`. Neither key nor the pair is unique: the same institution can issue multiple certificates to the same person.
- Protect both references on deletion so removing an institution or profile cannot silently remove its certificates.
- Use Django Admin's standard model form and permissions for creation and editing.

## Migration Plan

Apply `institutions.0002_certificate` after `institutions.0001_initial` and `profiles.0006_publicprofilesocialnetwork`. The migration adds a new table; no backfill is needed.
