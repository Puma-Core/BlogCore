# Tasks

## 1. Public certificates listing endpoint

- [x] 1.1 Add `PublicProfileCertificateViewSet` (list-only) resolving the profile by `public_username` and returning its publicly titled certificates ordered by `pk`.
- [x] 1.2 Register `authors/<str:public_username>/certificates` in the router with no detail route.
- [x] 1.3 Add tests for the public contract fields, title/author filtering, `pk` order, unknown profile 404, rejected writes and route resolution.

## 2. Verification

- [x] 2.1 Run `uv run python project/manage.py check`, `uv run ty check` and the full test suite.
