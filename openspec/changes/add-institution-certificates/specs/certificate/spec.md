## ADDED Requirements

### Requirement: Create an institution certificate for an existing profile

The system SHALL allow creation of a certificate in Django Admin with exactly one existing institution and exactly one existing public profile. Institutions and profiles SHALL each allow multiple certificates, including more than one certificate for the same pair.

#### Scenario: Record multiple certificates for one issuer and recipient

- **WHEN** an authorized admin saves two certificates for the same institution and public profile
- **THEN** both certificates are stored and associated with the selected institution and profile

#### Scenario: Reject a missing issuer or recipient

- **WHEN** an admin submits a certificate without selecting either its institution or its public profile
- **THEN** the form reports the missing selection and does not create a certificate

### Requirement: Preserve certificate references

The system SHALL prevent deletion of an institution or public profile while any certificate references it.

#### Scenario: Delete a referenced institution or profile

- **WHEN** deletion of an institution or public profile referenced by a certificate is attempted
- **THEN** deletion is rejected and the certificate retains both references
