## Why

The project needs reusable records for geographic places and their relationships.

## What Changes

- Add separate Django models for countries, states or provinces, cities, and neighborhoods.
- Prevent duplicate province names within a country and duplicate city names within a province.

## Capabilities

### New Capabilities

- `location-models`: Geographic hierarchy from countries to neighborhoods.

### Modified Capabilities

None.

## Impact

Adds a Django app and database migrations for the geographic models.
