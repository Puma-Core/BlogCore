## Goals / Non-Goals

**Goals:**

- Manage geographic records from Django admin with normalized names.
- Check exact country and state names against the catalog and scope states geographically.

**Non-Goals:**

- Validating cities or neighborhoods against countries.dev: the catalog exposes no reliable records for them, so those names stay flexible.
- Validating location writes outside Django admin or backfilling existing names.
- Storing external IDs or replacing local primary keys and foreign keys.

## Decisions

- Use `/name/{name}` for countries and `/places` with `ADM1` for states. Full name matching ignores case and accepts the ASCII spelling when supplied by the catalog. Store the catalog name with an initial capital rather than title-casing every word.
- Check a state against its selected country's ISO code, looking up the country code from the parent record for each changed form rather than duplicating it in the database.
- Trim whitespace and capitalize the first letter of city and neighborhood names without calling the catalog. Django stores them against the selected parent's local ID.
- Treat missing catalog matches as field validation errors. Service outages and invalid responses also prevent saving a country or state, but use a separate error so staff can retry.
