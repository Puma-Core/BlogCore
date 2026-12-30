## Context

The project has no shared model for geographic locations.

## Goals / Non-Goals

**Goals:**

- Represent the geographic hierarchy with reusable Django records.

**Non-Goals:**

- Storing street addresses or importing a geographic catalog.
- Adding endpoints or associating locations with existing domain models.

## Decisions

- `Country`, `State`, `City`, and `Neighborhood` have auto-generated IDs and names.
- A database constraint makes each state or province name unique within its country. The same name can appear in another country.
- A database constraint makes each city name unique within its state or province. The same name can appear in another state or province.
- Each geographic record other than `Country` references its immediate parent, so the city, state, and country follow the same chain without redundant foreign keys.
- Foreign keys use `PROTECT` to prevent accidental removal of a place with dependent records.
