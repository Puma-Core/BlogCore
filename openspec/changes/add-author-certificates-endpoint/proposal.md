## Why

Certificates are only exposed nested inside the author details response, which makes them impossible to paginate or consume on their own. Consumers need a dedicated read-only listing of a profile's public certificates.

## What Changes

- Add `GET /api/authors/<public_username>/certificates/`, a public read-only paginated listing of the profile's certificates with a non-empty title.
- Keep the nested `certificates` list in the author details response unchanged.
- No detail route for individual certificates in this change.

## Capabilities

### New Capabilities

- `author-certificates-endpoint`: public read-only listing of an author's public certificates by `public_username`.

### Modified Capabilities

None.

## Impact

- Affected code: `project/posts/views.py`, `project/posts/certificates.py`, `project/posts/serializers.py`, `project/app/router.py`.
- Affected tests: `project/tests/unit_test/profiles/views/test_public_certificate.py`.
- Dependencies: no new dependencies.
