## Why

The geographic hierarchy currently stops at neighborhoods. The project needs a street-level address tied to a neighborhood, and a way to associate institutions with the address where they are located.

## What Changes

- Add an `Address` model in `locations` with street name and number, optional apartment and floor, and a protected foreign key to `Neighborhood`, so city, state, and country resolve through the existing hierarchy.
- Add an `institutions` Django app with an `Institution` model holding name, description, image, and a protected foreign key to `Address`.
- Register both models in Django admin.
- Add Pillow as a dependency for Django's `ImageField`.

## Capabilities

### New Capabilities

- `street-address`: Street-level address linked to a neighborhood in the geographic hierarchy.
- `institution`: Institution record with descriptive data, image, and its street address.

### Modified Capabilities

None.

## Impact

Adds a migration to `locations`, a new `institutions` app and migration, and the Pillow dependency.
