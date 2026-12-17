## Context

`Post.draft` defaults to `true`, and the author-post endpoints currently query every post for the profile. The previous attempt to read `draft` from `request.data` is ineffective for GET requests and does not gate draft access.

## Goals / Non-Goals

**Goals:**
- Prevent anonymous and non-owner consumers from seeing draft posts in list or detail responses.
- Let the authenticated owner of a public profile request their own drafts with `?draft=true`.
- Keep the public endpoint read-only and anonymous-friendly for published content.
- Make the local seed expose at least one published post under the `admin` public profile.

**Non-Goals:**
- Add write operations for posts to the public API.
- Change the default `draft=true` value for newly created posts.
- Add draft-aware administration screens beyond the existing draft filter.
- Redesign authentication or add token-based public API auth.

## Decisions

### Use a boolean `draft` query parameter with owner gating

`draft` is parsed from `request.query_params`; truthy values (`1`, `true`, `yes`, `on`) request drafts. Draft access is granted only when the request user is authenticated and matches the public profile's `user_id`. Every other request filters `draft=False`, including requests with `?draft=true` from non-owners. This avoids leaking drafts while keeping the query parameter simple and consistent with the intended boolean filter.

### Apply the same rule to list and detail

Both list and detail querysets use the same draft filter so a draft cannot be reached by slug when it is absent from the collection. The owner can retrieve a draft detail with `?draft=true`, matching the list behavior.

## Risks / Trade-offs

- [Owner lists published posts with `?draft=true` and sees only drafts] -> Document that `draft=true` selects drafts, while omitting it selects published posts.
- [An owner requests a published detail with `?draft=true`] -> Responds 404 because the selected collection is drafts; omit the parameter to read published posts.
- [Fixture load into an existing database with a different profile at pk 3] -> The seed fixture owns its primary keys; reloading over concurrent local data may overwrite matching rows.

## Migration Plan

1. Implement the queryset filtering and query-parameter parsing in `PublicProfilePostViewSet`.
2. Update and extend endpoint tests for anonymous, owner, and non-owner behavior.
3. Add the admin public profile and published post to the local seed fixture and verify `/api/authors/admin/posts/` returns it.
4. Roll back by restoring the previous view and fixture; no database migration is required.
