## Context

The `Post.draft` field now defaults to `false`. Public author-post endpoints currently filter `draft=False`, and there is no legitimate public use case for exposing drafts through those routes.

## Goals / Non-Goals

**Goals:**
- Ensure the public author-post list and detail endpoints never return drafts.
- Ignore any `draft` query parameter from any consumer.
- Default newly created posts to published (`draft=false`).
- Make the local seed expose at least one published post under the `admin` public profile.

**Non-Goals:**
- Add write operations for posts to the public API.
- Add a public or authenticated draft listing endpoint.
- Add draft-aware administration screens beyond the existing draft filter.
- Redesign authentication or add token-based public API auth.

## Decisions

### Always filter the public queryset to `draft=False`

Both list and detail querysets permanently filter `draft=False`. The `draft` query parameter is ignored for every caller, including the authenticated owner of the public profile, so drafts can never be listed or reached by slug through the public API. Draft management remains in the Django admin.

### Default new posts to published

`Post.draft` defaults to `false`, so posts created without an explicit draft state are published and visible through the public API.

## Risks / Trade-offs

- [A consumer sends `?draft=true` expecting drafts] -> The parameter is ignored and the response contains only published posts.
- [Existing deployments rely on drafts being the default] -> The migration `0005_alter_post_draft` changes the default to `false` for future posts; existing rows keep their stored value.
- [Fixture load into an existing database with a different profile at pk 3] -> The seed fixture owns its primary keys; reloading over concurrent local data may overwrite matching rows.

## Migration Plan

1. Apply the strict `draft=False` filter in `PublicProfilePostViewSet`.
2. Keep migration `0005_alter_post_draft` for the new default.
3. Update endpoint and model tests, and verify `/api/authors/admin/posts/` with the seed fixture.
4. Roll back by restoring the previous view, model default, and migration state.
