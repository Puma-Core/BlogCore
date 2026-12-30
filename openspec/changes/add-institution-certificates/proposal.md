## Why

Institutions need to record certificates for people who already have a public profile.

## What Changes

- Add certificate creation in Django Admin using an existing institution and public profile.
- Allow each institution and each profile to be associated with multiple certificates.

## Capabilities

### New Capabilities

- `certificate`: Creation and ownership of institution-issued certificate records.

### Modified Capabilities

None.

## Impact

Adds one Django model, one additive migration in `institutions`, and one Django Admin entry. Builds on `add-address-and-institution`.
