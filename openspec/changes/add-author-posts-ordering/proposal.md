## Why

The public author-post list endpoint always returns posts ordered by `pk`. Consumers that show a profile's articles need to request a different order (newest first, by title) without changing the public response contract.

## What Changes

- Add an optional `ordering` query parameter to `GET /api/authors/<public_username>/posts/` accepting `created_at`, `-created_at`, `title` and `-title`.
- Keep `pk` ordering as the default when the parameter is omitted.
- Reject unsupported `ordering` values with HTTP 400 and no posts in the response.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `public-profile-posts-endpoint`: the public collection supports configurable ordering through the `ordering` query parameter.

## Impact

- Affected code: `project/posts/views.py`.
- Affected tests: `project/tests/unit_test/posts/views/test_public_post.py`.
- Dependencies: no new dependencies.
