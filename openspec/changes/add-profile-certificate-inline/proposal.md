## Why

Staff profile owners need to record credentials from their own profile in Django Admin. Visitors should be able to see those credentials without mistaking self-reports for issuer records.

## What Changes

- Add an append-only Certificates inline to the existing public profile change form. Owners select an existing institution and enter a title; the server assigns the profile and marks the record self-reported.
- Require a title in the separate, permissioned certificate admin. Existing certificate references and deletion protections stay in place.
- Include a minimal certificate list in public author details. Untitled legacy records are retained but not published.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `certificate`: Adds profile-owner creation, required titles for new admin records, and server-owned provenance. Builds on the active `add-institution-certificates` change.
- `author-details-endpoint`: Adds a read-only public certificate list.
