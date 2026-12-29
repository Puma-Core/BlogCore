## Decisions

| Area | Decision |
|---|---|
| Profile admin | Reuse the existing profile change page and owner check. An active staff owner can manage their own self-reported certificates without global certificate permissions. The inline is not part of onboarding. |
| Saved certificates | Use Django's tabular inline for editable self-reported rows in ascending record ID order, followed by blank add rows. Use the native Delete checkbox for saved rows (applied on Save) and native JavaScript Remove for unsaved rows. Below the inline, show only that profile's institution-issued records, including legacy records, as read-only text in ascending record ID order. |
| Record binding | Django's inline formset binds existing rows from the saved profile's self-reported queryset and assigns the recipient to new rows. Ignore posted recipient and provenance. Reject missing, duplicate, and out-of-scope row IDs and row controls that target existing records from new rows, including when Django skips row errors for a checked Delete box. |
| Form fields | Require an existing institution, a title, a free-text study level of up to 32 characters, and an HTTP(S) link for new rows in both admin forms. The plain-text description is optional. Use Django URL validation without fetching the link. Do not offer institution-management controls in the inline. Mark provenance on the server; it is read-only in standalone admin. |
| Study level suggestions | Store the entered text on the certificate. Use one query per form page for distinct, sorted, non-empty levels from titled certificates. Render one escaped native datalist per page and link every study level input to it, including cloned inline rows. |
| Public details | Return titled certificates in ascending record ID order with only `title`, `institution` (the institution name), `is_self_reported`, `link`, `description`, and `study_level`. Prefetch the ordered rows with their institution in one query. Treat descriptions as text, not trusted HTML. |
| Existing data | Migration 0003 preserved records that predate titles with an empty title and `is_self_reported=false`. Migration 0004 adds empty links and descriptions to existing records once, without changing identifiers, references, titles, or provenance. Migration 0005 likewise adds empty study levels without changing existing metadata. Both forms let authorized users correct a legacy record without inventing links or study levels that were already empty. |

## Non-Goals

- Adding certificates to another person's profile through self-service.
- Changing the standalone certificate admin's permission model or changing profile onboarding.
- Editing or deleting issuer records through the profile inline, creating institutions there, or adding a public write API.
- Maintaining a separate study-level catalog or retaining values after no titled certificate uses them.
- Verifying credential authenticity, fetching certificate links, rendering descriptions as HTML, or inventing missing legacy data.
