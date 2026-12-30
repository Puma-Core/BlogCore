## Why

Staff profile owners need to record credentials from their own profile in Django Admin. Visitors should be able to see those credentials without mistaking self-reports for issuer records.

## What Changes

- Let active staff owners add, edit, and remove their own self-reported certificates in the existing public profile change form. New rows require an existing institution, a title, a study level (free text, up to 32 characters), and an HTTP(S) link. A plain-text description is optional. The server assigns the profile and provenance.
- Show saved self-reported certificates as editable rows with a Delete checkbox that takes effect on Save. Show institution-issued certificates in a read-only subsection of the same block; they remain editable only in the permissioned standalone certificate admin.
- Require the same credential fields in the separate, permissioned certificate admin. Existing certificate references and deletion protections stay in place.
- Suggest study levels already in use on titled certificates in both admin forms without restricting new entries.
- Include the link, description, and study level in the public certificate list. Keep untitled legacy records out of the list and show empty metadata for titled records that predate these fields.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `certificate`: Adds profile-owner management of self-reported certificates, a required title, link, and study level for new rows, an optional description, and server-owned provenance. Builds on the active `add-institution-certificates` change.
- `author-details-endpoint`: Adds a read-only public certificate list.
