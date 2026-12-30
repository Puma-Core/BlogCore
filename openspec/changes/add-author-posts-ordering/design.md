## Context

`PublicProfilePostViewSet.get_queryset` returns `queryset.with_content_preview().order_by("pk")` for the list action. The response contract is the five fields of `PostListSerializer` and pagination stays on `PageNumberPagination`.

## Goals

- Allow the consumer to choose the list order through a single `ordering` query parameter.
- Keep the default order and the response contract unchanged.

## Decisions

- `ordering` accepts exactly `created_at`, `-created_at`, `title` and `-title`; the leading `-` means descending, matching Django `order_by` semantics.
- An omitted `ordering` keeps `pk`. An empty or unknown value responds HTTP 400 with `{"ordering": "Ordering must be one of: created_at, -created_at, title, -title."}`.
- Validation lives in `PublicProfilePostViewSet.get_ordering`; the detail action ignores the parameter.

## Non-Goals

- Multi-field ordering, filtering, field selection and changes to pagination.
- Ordering the detail endpoint.
