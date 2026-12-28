## ADDED Requirements

### Requirement: Store geographic places in a hierarchy

The system SHALL store countries, states or provinces, cities, and neighborhoods as separate records with an automatically generated ID and a name. Each state SHALL reference a country, each city SHALL reference a state, and each neighborhood SHALL reference a city. A place with dependent records SHALL be protected from deletion.

#### Scenario: Resolve a neighborhood's geographic parents

- **WHEN** a neighborhood is stored for a city in a state in a country
- **THEN** its city, state, and country can be retrieved through the parent relationships

#### Scenario: Delete a place that has a dependent record

- **WHEN** deletion is requested for a place referenced by a child place
- **THEN** the system rejects the deletion
