## ADDED Requirements

### Requirement: Store an institution with its address

The system SHALL store an institution with a name, description, image, and a reference to the street address where it is located. Deleting an address with dependent institutions SHALL be rejected.

#### Scenario: Retrieve the location of an institution

- **WHEN** an institution is stored for an address
- **THEN** the institution's address and its full geographic hierarchy are retrievable through the address relationship

#### Scenario: Delete an address that has an institution

- **WHEN** deletion is requested for an address referenced by an institution
- **THEN** the system rejects the deletion
