## Context

`Post` has `created_at` (`auto_now_add`) and `draft` (default `false`). `PublicProfilePostViewSet` lists published posts and already accepts an `ordering` query parameter.

## Goals

- Store when a post was published: `published_at == created_at` for published posts, empty for drafts.
- Make the public list default to newest published first.

## Decisions

- `Post.published_at` is a nullable `DateTimeField`. `Post.save` sets it to `None` when `draft` is true and to `created_at` otherwise, including transitions draft → published and published → draft. For new rows `created_at` is assigned by Django during the insert, so `save` writes the matching `published_at` right after the insert.
- Migration `0006_post_published_at` adds the field and backfills published posts with `published_at = F("created_at")`; drafts stay `NULL`.
- The list default order becomes `("-published_at", "-pk")`; `LIST_ORDERINGS` accepts `published_at` and `-published_at` in addition to `created_at`, `title` and their descending forms. Drafts remain excluded from the public endpoint, so an empty `published_at` never appears there.
- `published_at` is not added to the public serializer contract; the five response fields stay unchanged.

## Non-Goals

- Exposing `published_at` in the public API response.
- Filtering by publication date or scheduling future publications.
- Changing the admin interface.
