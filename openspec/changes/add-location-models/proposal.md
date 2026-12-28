## Why

The project needs reusable geographic records so addresses can reference existing places rather than storing each geographic name as free text.

## What Changes

- Add separate Django models for countries, states or provinces, cities, and neighborhoods.
- Add an address model that links to a neighborhood and stores a street, apartment, and floor.

## Capabilities

### New Capabilities

- `location-models`: Geographic hierarchy and street-level addresses.

### Modified Capabilities

None.

## Impact

Adds a Django app and database migrations for the five models.
