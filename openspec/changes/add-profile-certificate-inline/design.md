## Decisions

| Area | Decision |
|---|---|
| Profile admin | Reuse the existing profile change page and owner check. An active staff owner can append certificates without global certificate permissions. The inline is not part of onboarding. |
| Record binding | Bind the recipient to the profile being edited through the inline formset. Ignore a posted recipient and reject attempts to submit existing certificate IDs. |
| Form fields | Offer an existing institution and a required title. Do not offer institution-management controls. Mark provenance on the server; it is read-only in standalone admin. |
| Public details | Return titled certificates in ascending record creation ID order as `title`, `institution` (the institution name), and `is_self_reported`. Prefetch the ordered rows with their institution in one query. |
| Existing data | Add the fields in an additive migration. Keep existing records and references with an empty title and `is_self_reported=false`; do not invent titles or infer verification. |

## Non-Goals

- Adding certificates to another person's profile through self-service.
- Changing the standalone certificate admin's permission model or changing profile onboarding.
- Editing or deleting certificate rows through the profile inline, creating institutions there, or adding a public write API.
- Verifying credential authenticity or backfilling legacy titles.
