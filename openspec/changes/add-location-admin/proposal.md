## Why

Staff need to manage geographic records from Django admin without entering names that do not exist in the geographic catalog.

## What Changes

- Register countries, states, cities, and neighborhoods in Django admin.
- Validate new or changed names with countries.dev and save the catalog spelling and capitalization.
- Show a field error when a place is missing or the catalog cannot be consulted.

## Capabilities

### New Capabilities

- `location-admin`: Geographic record management and catalog validation in Django admin.

### Modified Capabilities

None.

## Impact

Adds Django admin forms and outbound HTTPS calls to countries.dev when a geographic record is created or changed.
