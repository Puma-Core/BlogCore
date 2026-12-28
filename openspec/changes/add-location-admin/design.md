## Goals / Non-Goals

**Goals:**

- Manage geographic records from Django admin with normalized names.
- Check exact names against the catalog and scope subordinate locations geographically.

**Non-Goals:**

- Validating location writes outside Django admin or backfilling existing names.
- Storing external IDs or replacing local primary keys and foreign keys.
- Verifying a neighborhood's exact parent city through countries.dev. The catalog exposes a country and first-level administrative code, so validation can check the province while Django stores the selected city locally.

## Decisions

- Use `/name/{name}` for countries and `/places` for provincial (`ADM1`), city, and neighborhood (`PPLX`) records. Full name matching ignores case and accepts the ASCII spelling when supplied by the catalog. Store the catalog name, with an initial capital, rather than title-casing every word.
- Check a state against its selected country's ISO code. Check cities and neighborhoods against the selected province's GeoNames code. Look up the relevant codes from the parent records for each changed form rather than duplicating them in the database.
- Treat missing matches as field validation errors. Service outages and invalid responses also prevent a save, but use a separate error so staff can retry.
