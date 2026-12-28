## Context

The project has no shared model for geographic locations or street addresses.

## Goals / Non-Goals

**Goals:**

- Represent the geographic hierarchy with reusable Django records.
- Keep the street, apartment, and floor on the address.

**Non-Goals:**

- Importing a geographic catalog or integrating an external address service.
- Adding endpoints or associating addresses with existing domain models.

## Decisions

- `Country`, `State`, `City`, and `Neighborhood` have auto-generated IDs and names. Names need not be unique because different places can share a name.
- Each geographic record other than `Country` references its immediate parent. `Address` references `Neighborhood`, so the city, state, and country follow the same chain without redundant foreign keys.
- Foreign keys use `PROTECT` to prevent accidental removal of a place with dependent records.
- Street is required. Apartment and floor are optional text fields, allowing labels such as `2B` and `PB`.
