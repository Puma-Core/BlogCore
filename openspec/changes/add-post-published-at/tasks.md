# Tasks

## 1. Persist published_at on posts

- [x] 1.1 Add nullable `published_at` to `Post`: `created_at` for posts created as published, the publish moment (`updated_at`) for drafts published later, and `NULL` while draft.
- [x] 1.2 Add migration `0006_post_published_at` with the field and a backfill for existing published posts.
- [x] 1.3 Add model and backfill tests for published, draft, draft → published and published → draft states.

## 2. Default list order

- [x] 2.1 Order the public author-post list by `published_at` descending by default and accept `published_at` / `-published_at` in `ordering`.
- [x] 2.2 Update endpoint tests for the new default order, the new ordering values and the updated error message.

## 3. Verification

- [x] 3.1 Run `uv run python project/manage.py check`, `uv run ty check` and the full test suite.
