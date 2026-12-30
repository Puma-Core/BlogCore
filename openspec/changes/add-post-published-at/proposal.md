## Why

The public author-post list should show the newest published articles first. Ordering by `published_at` requires a stored publication timestamp that matches `created_at` for published posts and stays empty for drafts.

## What Changes

- Add a nullable `published_at` timestamp to `Post`: posts created as published store their `created_at`, a draft published later stores the moment of the draft → published change, and drafts store no `published_at`.
- Backfill existing posts through a data migration: published posts get `published_at = created_at`, drafts keep `published_at` empty.
- Change the public author-post list default order to `published_at` descending (newest first) and accept `published_at` and `-published_at` in the `ordering` query parameter.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `post-model`: posts expose `published_at`, synchronized with `created_at` for published posts and empty for drafts.
- `public-profile-posts-endpoint`: the default list order is `published_at` descending and `ordering` accepts `published_at` and `-published_at`.

## Impact

- Affected code: `project/posts/models.py`, `project/posts/views.py`, `project/posts/migrations/0006_post_published_at.py`.
- Affected tests: `project/tests/unit_test/posts/`.
- Dependencies: no new dependencies.
