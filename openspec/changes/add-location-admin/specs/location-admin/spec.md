## ADDED Requirements

### Requirement: Manage geographic places in Django admin

Staff with the relevant permissions SHALL be able to add and edit countries, states, cities, and neighborhoods in Django admin. Parent relationships SHALL continue to be stored by local record ID.

#### Scenario: Add a city in a selected state

- **WHEN** staff submit a valid catalog city and select its state in Django admin
- **THEN** the city is stored with the selected state's local ID

### Requirement: Validate and capitalize catalog names

The admin SHALL require a full country, state, city, or neighborhood name matched without regard to letter case. It SHALL save the catalog spelling with an initial capital, check states within the selected country, and check cities and neighborhoods within the selected province.

#### Scenario: Add a place using lowercase

- **WHEN** staff enter the full name of a matching place in lowercase
- **THEN** the admin stores the capitalized catalog name

#### Scenario: Add a place with no matching catalog record

- **WHEN** the entered name has no exact match in the required geographic scope
- **THEN** the admin displays `{place} no fue encontrado.` on the name field and does not save the place

#### Scenario: The catalog cannot be consulted

- **WHEN** the catalog request fails for a reason other than a missing result
- **THEN** the admin displays a retryable error and does not save the place
