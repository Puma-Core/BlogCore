## Why

Staff need to manage geographic records from Django admin. Countries and states must exist in the geographic catalog; countries.dev has no reliable city or neighborhood records, so those levels stay free-form.

## What Changes

- Register countries, states, cities, and neighborhoods in Django admin.
- Validate new or changed country and state names with countries.dev and save the catalog spelling and capitalization.
- Show a field error when a country or state is missing or the catalog cannot be consulted.
- Store city and neighborhood names as entered (trimmed, initial capital) without consulting the catalog.

## Capabilities

### New Capabilities

- `location-admin`: Geographic record management in Django admin with catalog validation for countries and states.

### Modified Capabilities

None.

## Impact

Adds Django admin forms and outbound HTTPS calls to countries.dev when a country or state is created or changed.
