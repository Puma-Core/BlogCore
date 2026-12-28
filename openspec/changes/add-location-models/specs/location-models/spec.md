## ADDED Requirements

### Requirement: Store geographic places in a hierarchy

The system SHALL store countries, states or provinces, cities, and neighborhoods as separate records with an automatically generated ID and a name. Each state SHALL reference a country, each city SHALL reference a state, and each neighborhood SHALL reference a city. A place with dependent records SHALL be protected from deletion.

#### Scenario: Resolve a neighborhood's geographic parents

- **WHEN** a neighborhood is stored for a city in a state in a country
- **THEN** its city, state, and country can be retrieved through the parent relationships

#### Scenario: Delete a place that has a dependent record

- **WHEN** deletion is requested for a place referenced by a child place or address
- **THEN** the system rejects the deletion

### Requirement: Store street-level addresses

An address SHALL reference a neighborhood and store a required street and optional text values for apartment and floor.

#### Scenario: Store a street address without apartment details

- **WHEN** an address is saved with a street and neighborhood but no apartment or floor
- **THEN** the address is stored with those optional fields empty

#### Scenario: Store an apartment address

- **WHEN** an address is saved with a street, neighborhood, and apartment and floor labels
- **THEN** both labels are stored as entered
