## ADDED Requirements

### Requirement: Add certificates from one's own public profile

The profile change form in Django Admin SHALL let an active staff owner append a certificate without granting global certificate permissions. The inline SHALL accept only a title and a selection from existing institutions as editable inputs. It SHALL NOT allow creating, changing, or deleting institutions, editing or deleting existing certificates, or adding certificates during onboarding.

#### Scenario: An owner records a credential

- **WHEN** an active staff owner selects an existing institution and enters a title on their profile change form
- **THEN** the system adds a certificate to the profile being edited and marks it self-reported
- **AND** any submitted recipient or provenance value is ignored

#### Scenario: Required certificate data is missing

- **WHEN** a submitted new certificate row is missing either its institution or its title
- **THEN** the form identifies the missing field and does not create the certificate

#### Scenario: A request targets another profile or an existing record

- **WHEN** a user submits to someone else's profile change page or includes an existing certificate ID in the inline
- **THEN** the request does not create or change a certificate or delete an existing record

### Requirement: Require a title and preserve certificate provenance

The standalone certificate admin SHALL continue to require its existing model permissions. It SHALL require a title as well as an existing institution and profile, and it SHALL NOT allow provenance to be set through the form. Existing certificate references SHALL remain protected on deletion.

#### Scenario: A permitted issuer adds a certificate

- **WHEN** a staff user with the existing add permission selects an institution and a profile and enters a title in the standalone certificate admin
- **THEN** the certificate is saved with `is_self_reported=false` regardless of any submitted provenance value

#### Scenario: An existing certificate has no title during migration

- **WHEN** certificate data from before titles were introduced is migrated
- **THEN** the existing certificate retains both references and has an empty title and `is_self_reported=false`
