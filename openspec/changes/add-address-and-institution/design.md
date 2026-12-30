## Context

`locations` already stores `Country → State → City → Neighborhood` with `PROTECT` deletion and uniqueness constraints. An earlier `Address` model was introduced in migration `0005` and removed in `0006` before the geographic hierarchy was settled; now that the hierarchy exists, the street level can be built on top of `Neighborhood`.

## Goals / Non-Goals

**Goals:**

- Represent a street address linked to one neighborhood, from which city, state, and country are reachable through the existing parent chain.
- Represent an institution with its name, description, image, and the address where it is located.

**Non-Goals:**

- Adding REST endpoints, serializers, or OpenAPI schema entries.
- Adding fields to `Institution` beyond name, description, image, and address (no timestamps, slugs, categories, contact data, or links to posts or profiles).
- Importing or validating street names against an external catalog.
- Geocoding, coordinates, or map integration.

## Decisions

- `Address` lives in `locations` with `street`, a required `number`, optional `apartment` and `floor`, and a `PROTECT` foreign key to `Neighborhood` with `related_name="addresses"`. No redundant foreign keys to city, state, or country: the parent chain resolves them.
- `Institution` lives in a dedicated `institutions` app with `name`, `description`, `image` (`ImageField` under `institutions/`, using the configured default media storage), and a `PROTECT` foreign key to `locations.Address` with `related_name="institutions"`.
- Both foreign keys use `PROTECT`, matching the existing geographic hierarchy.
- Pillow is added to project dependencies because Django's `ImageField` requires it.
