## Context

`Post` has `created_at` (`auto_now_add`) and `draft` (default `false`). `PublicProfilePostViewSet` lists published posts and already accepts an `ordering` query parameter.

## Goals

- Store when a post was published: `published_at == created_at` for published posts, empty for drafts.
- Make the public list default to newest published first.

## Decisions

- `Post.published_at` is a nullable `DateTimeField`. `Post.save` keeps it `None` when `draft` is true. A post created as published gets `published_at = created_at`; a draft that is published later gets `published_at = updated_at` (the moment of the draft → published change), not its old `created_at`; publishing again after returning to draft records the new publish moment.
- Migration `0006_post_published_at` adds the field and backfills published posts with `published_at = F("created_at")`; drafts stay `NULL`.
- The list default order becomes `("-published_at", "-pk")`; `LIST_ORDERINGS` accepts `published_at` and `-published_at` in addition to `created_at`, `title` and their descending forms. Drafts remain excluded from the public endpoint, so an empty `published_at` never appears there.
- `published_at` is not added to the public serializer contract; the five response fields stay unchanged.

## Non-Goals

- Exposing `published_at` in the public API response.
- Filtering by publication date or scheduling future publications.
- Changing the admin interface.
