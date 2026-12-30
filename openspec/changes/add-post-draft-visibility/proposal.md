## Why

Posts have a `draft` flag, but the public author-post endpoints must never expose drafts. The local seed fixture also references public-profile author ids without an `admin` profile, so `/api/authors/admin/posts/` returned zero posts.

## What Changes

- Restrict the public author-post list and detail endpoints strictly to published (`draft=false`) posts, ignoring any `draft` query parameter even for authenticated users.
- Change the default `draft` value for newly created posts to `false`.
- Add the `admin` public profile and a published admin post to `project/fixtures/local_seed.json`.

## Capabilities

### New Capabilities
- `post-draft-visibility`: guarantees that draft posts are never exposed through the public author-post endpoints.

### Modified Capabilities
- `post-model`: the `draft` field defaults to `false` for newly created posts.
- `public-profile-posts-endpoint`: the public collection and detail resources always exclude drafts.

## Impact

- Affected code: `project/posts/views.py`, `project/posts/models.py`.
- Affected tests: `project/tests/unit_test/posts/`.
- Affected data: `project/fixtures/local_seed.json`.
- Dependencies: no new dependencies.
