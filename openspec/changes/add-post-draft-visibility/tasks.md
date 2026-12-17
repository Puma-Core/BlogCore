# Tasks

## 1. Draft visibility in the public author-post endpoint

- [x] 1.1 Filter `PublicProfilePostViewSet` querysets to published posts by default and parse `draft` from `query_params`.
- [x] 1.2 Allow `draft=true` only for the authenticated owner of the requested public profile and apply the rule to both list and detail actions.
- [x] 1.3 Add or update endpoint tests covering anonymous lists/details, ignored anonymous `draft=true`, owner draft listing/detail, and non-owner draft denial; run `uv run pytest project/tests/unit_test/posts`.

## 2. Local seed fixture

- [x] 2.1 Add an `admin` public profile linked to the admin user and a published admin post to `project/fixtures/local_seed.json`.
- [x] 2.2 Verify the fixture loads and `/api/authors/admin/posts/` returns the admin post.

## 3. Verification

- [x] 3.1 Run `uv run python project/manage.py check` and the full test suite.
