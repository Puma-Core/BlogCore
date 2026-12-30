## ADDED Requirements

### Requirement: Store geographic places in a hierarchy

The system SHALL store countries, states or provinces, cities, and neighborhoods as separate records with an automatically generated ID and a name. Each state SHALL reference a country, each city SHALL reference a state, and each neighborhood SHALL reference a city. A place with dependent records SHALL be protected from deletion.

#### Scenario: Resolve a neighborhood's geographic parents

- **WHEN** a neighborhood is stored for a city in a state in a country
- **THEN** its city, state, and country can be retrieved through the parent relationships

#### Scenario: Delete a place that has a dependent record

- **WHEN** deletion is requested for a place referenced by a child place
- **THEN** the system rejects the deletion

### Requirement: Keep state and province names unique within a country

The database SHALL reject duplicate state or province names within the same country and SHALL allow the same name in different countries.

#### Scenario: Store states with the same name

- **WHEN** a state is created with the name of an existing state
- **THEN** the database rejects it if both belong to the same country and accepts it if they belong to different countries

### Requirement: Keep city names unique within a state or province

The database SHALL reject duplicate city names within the same state or province and SHALL allow the same name in different states or provinces.

#### Scenario: Store cities with the same name

- **WHEN** a city is created with the name of an existing city
- **THEN** the database rejects it if both belong to the same state or province and accepts it if they belong to different ones
