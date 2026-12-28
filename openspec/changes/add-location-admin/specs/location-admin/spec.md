## ADDED Requirements

### Requirement: Manage geographic places in Django admin

Staff with the relevant permissions SHALL be able to add and edit countries, states, cities, and neighborhoods in Django admin. Parent relationships SHALL continue to be stored by local record ID.

#### Scenario: Add a city in a selected state

- **WHEN** staff submit a city and select its state in Django admin
- **THEN** the city is stored with the selected state's local ID

### Requirement: Validate country and state names against the catalog

The admin SHALL require a full country name and a full state name matched against the catalog without regard to letter case, save the catalog spelling with an initial capital, and check states within the selected country. Cities and neighborhoods SHALL NOT be validated against the catalog: the admin stores the entered name with whitespace trimmed and an initial capital.

#### Scenario: Add a country or state using lowercase

- **WHEN** staff enter the full name of a matching country or state in lowercase
- **THEN** the admin stores the capitalized catalog name

#### Scenario: Add a city or neighborhood without a catalog record

- **WHEN** staff submit any city or neighborhood name for the selected parent
- **THEN** the admin stores it with an initial capital without consulting the catalog

#### Scenario: Add a country or state with no matching catalog record

- **WHEN** the entered country or state name has no exact match in the required geographic scope
- **THEN** the admin displays `{place} no fue encontrado.` on the name field and does not save the place

#### Scenario: The catalog cannot be consulted

- **WHEN** the catalog request fails for a reason other than a missing result while saving a country or state
- **THEN** the admin displays a retryable error and does not save the place
