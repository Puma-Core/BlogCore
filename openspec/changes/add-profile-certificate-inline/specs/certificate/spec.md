## ADDED Requirements

### Requirement: Manage self-reported certificates from one's own public profile

The profile change form in Django Admin SHALL let an active staff owner add, edit, and remove their own self-reported certificates without granting global certificate permissions. New rows SHALL require a title, a study level, an HTTP(S) link, and a selection from existing institutions, with an optional plain-text description. The inline SHALL NOT allow creating, changing, or deleting institutions, modifying issuer records, or managing certificates during onboarding.

#### Scenario: An owner records a credential

- **WHEN** an active staff owner selects an existing institution and enters a title, study level, valid HTTP(S) link, and plain-text description on their profile change form
- **THEN** the system saves those fields on a certificate linked to the profile being edited and marks it self-reported
- **AND** any submitted recipient or provenance value is ignored

#### Scenario: An owner reopens their profile after saving

- **WHEN** an active staff owner opens their saved profile change form
- **THEN** the Certificates block shows their saved self-reported certificates in ascending record ID order as editable inline rows, followed by blank add rows
- **AND** each saved editable row has a Delete checkbox; unsaved rows use Django's native Remove control
- **AND** institution-issued records for that profile are shown separately in ascending record ID order as read-only text, with a label for untitled records; they can be changed only through the existing permissioned standalone admin
- **AND** the block does not show records from other profiles and is not shown during onboarding

#### Scenario: An owner edits or deletes a self-reported certificate

- **WHEN** the owner changes a saved self-reported row or checks its Delete box and saves a valid profile form
- **THEN** the same certificate is updated without changing its profile or provenance, or deleted if marked
- **AND** a deleted certificate no longer appears in public profile details
- **AND** merely opening the form, checking Delete without saving, or submitting an invalid profile form does not delete a record

#### Scenario: An owner corrects a legacy self-reported certificate

- **WHEN** the owner changes a self-reported certificate whose link or study level is already empty
- **THEN** the owner can save the correction without supplying values for the fields that were already empty

#### Scenario: Required certificate data is missing

- **WHEN** a submitted new certificate row is missing its institution, title, study level, or link
- **THEN** the form identifies the missing field and does not create the certificate

#### Scenario: A valid certificate is submitted without a description

- **WHEN** either admin form is submitted with the required data and no description
- **THEN** the certificate is saved with an empty description

#### Scenario: A request targets another profile or contains invalid row binding

- **WHEN** a user submits to someone else's profile change page, submits an initial row that does not identify a distinct editable certificate on their own profile, or includes an existing certificate ID or Delete request in a new row
- **THEN** the request does not create, change, or delete any certificate, even if an invalid row is marked for deletion

### Requirement: Validate certificate data and preserve provenance

The standalone certificate admin SHALL continue to require its existing model permissions. For a new certificate it SHALL require a title, a study level, an HTTP(S) link, and an existing institution and profile. The plain-text description SHALL be optional. It SHALL NOT allow provenance to be set through the form. Existing certificate references SHALL remain protected on deletion.

#### Scenario: A permitted issuer adds a certificate

- **WHEN** a staff user with the existing add permission selects an institution and profile and enters a title, study level, valid HTTP(S) link, and plain-text description in the standalone certificate admin
- **THEN** the certificate is saved with those fields and `is_self_reported=false` regardless of any submitted provenance value

#### Scenario: An invalid or non-HTTP(S) link is submitted

- **WHEN** a new certificate in either admin form is submitted with a malformed link or a scheme other than HTTP or HTTPS
- **THEN** the form identifies the invalid link and does not create the certificate or fetch the URL

#### Scenario: An existing certificate has no title during migration

- **WHEN** certificate data from before titles were introduced is migrated
- **THEN** the existing certificate retains both references and has an empty title and `is_self_reported=false`

#### Scenario: An existing certificate predates links and descriptions

- **WHEN** migration 0004 adds links and descriptions to the certificate table
- **THEN** each existing certificate keeps its ID, references, title, and provenance and receives empty strings for both new fields without adding permanent defaults

#### Scenario: A permitted issuer corrects a legacy certificate

- **WHEN** a permitted issuer edits a legacy certificate whose link or study level is already empty
- **THEN** the issuer can save the correction without supplying values for the fields that were already empty

### Requirement: Accept and suggest free-text study levels

Both admin forms SHALL accept a study level as plain text of up to 32 characters. A study level SHALL be required for every new certificate. Suggestions SHALL be distinct, non-empty study levels from currently stored titled certificates, sorted by study level and rendered as escaped text in a shared list on each form page.

#### Scenario: A new study level is submitted

- **WHEN** either admin form is submitted with otherwise valid data and a non-empty study level of up to 32 characters
- **THEN** the certificate stores that study level whether or not it is already suggested

#### Scenario: The study level is too long

- **WHEN** either admin form is submitted with a study level of 33 or more characters
- **THEN** the form identifies the invalid length and does not create the certificate

#### Scenario: A form offers previously saved study levels

- **WHEN** a user opens either admin form and titled certificates from either flow have a study level
- **THEN** the form suggests each distinct non-empty level from those certificates exactly once while allowing other text
- **AND** levels used only by untitled certificates are not suggested
- **AND** newly added inline rows use the same list as the initial inline row

#### Scenario: An existing certificate predates study levels

- **WHEN** migration 0005 adds the study level column
- **THEN** each existing certificate receives an empty string for `study_level` without a permanent default or changes to its existing data
