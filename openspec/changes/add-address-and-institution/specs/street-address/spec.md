## ADDED Requirements

### Requirement: Store a street address within a neighborhood

The system SHALL store a street address with a street name, a street number, optional apartment and floor, and a reference to a single neighborhood. Deleting a neighborhood with dependent addresses SHALL be rejected.

#### Scenario: Resolve a street address's geographic hierarchy

- **WHEN** an address is stored for a neighborhood in a city in a state in a country
- **THEN** its neighborhood, city, state, and country can be retrieved through the parent relationships

#### Scenario: Delete a neighborhood that has an address

- **WHEN** deletion is requested for a neighborhood referenced by an address
- **THEN** the system rejects the deletion
