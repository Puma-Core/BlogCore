## MODIFIED Requirements

### Requirement: Consulta de detalles públicos por nombre público

The system SHALL expose a read-only HTTP resource for retrieving an author by `public_username`. A successful response SHALL contain only the public fields `public_username`, `first_name`, `last_name`, `title`, `subtitle`, `specialty`, `short_description`, `photo_url`, `fullname`, `social_networks`, and `certificates`.

#### Scenario: A visitor requests an existing profile by public username

- **WHEN** a client sends GET to `/api/authors/<public_username>/` for an existing profile, with or without a session
- **THEN** the system responds HTTP 200 with exactly the public fields defined above
- **AND** `certificates` lists titled certificates in ascending record ID order, each containing only `title`, `institution` (the institution name), and `is_self_reported`
- **AND** `certificates` is an empty list if there are no titled certificates

#### Scenario: A visitor requests a missing profile

- **WHEN** a client sends GET with a `public_username` that does not match a profile
- **THEN** the system responds HTTP 404 without returning another profile's data

#### Scenario: A visitor requests an invalid public username

- **WHEN** a client sends GET with an empty, malformed, or invalid `public_username`
- **THEN** the system responds HTTP 404 and does not attempt another profile lookup criterion
