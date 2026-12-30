# Tasks

## 1. Configurable ordering in the public author-post list

- [x] 1.1 Add `ordering` query parameter validation to `PublicProfilePostViewSet` accepting `created_at`, `-created_at`, `title` and `-title`, keeping `pk` as the default.
- [x] 1.2 Reject empty or unknown `ordering` values with HTTP 400 and the defined error body.
- [x] 1.3 Add endpoint tests for default order, each valid ordering, unchanged contract fields and invalid values.

## 2. Verification

- [x] 2.1 Run `uv run python project/manage.py check` and the full test suite.
