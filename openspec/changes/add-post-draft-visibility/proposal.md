## Why

Posts now have a `draft` flag that defaults to `true`, but the public author-post endpoints still expose drafts to anonymous consumers and ignore the `draft` query parameter. In addition, the local seed fixture references public-profile author ids without an `admin` profile, so `/api/authors/admin/posts/` returns zero posts.

## What Changes

- Restrict the public author-post list and detail endpoints to published (`draft=false`) posts by default.
- Support `?draft=true` only for the authenticated owner of the public profile to list or retrieve their drafts; other consumers never receive draft posts.
- Read the `draft` option from query parameters instead of the request body.
- Add the `admin` public profile and a published admin post to `project/fixtures/local_seed.json`.

## Capabilities

### New Capabilities
- `post-draft-visibility`: controls which consumers can list and retrieve draft posts through the author-post endpoints.

### Modified Capabilities
- `public-profile-posts-endpoint`: the public collection and detail resources exclude drafts unless the owner explicitly requests them.

## Impact

- Affected code: `project/posts/views.py`.
- Affected tests: `project/tests/unit_test/posts/views/test_public_post.py`.
- Affected data: `project/fixtures/local_seed.json`.
- Dependencies: no new dependencies.
