## Context

`PublicProfileViewSet` serves author details and serializes `certificates` from `public_certificates()` (`publicly_titled_certificates().select_related("institution").order_by("pk")`). `PublicCertificateSerializer` already defines the public certificate contract.

## Goals

- Expose the author's public certificates as their own paginated list resource.

## Decisions

- New `PublicProfileCertificateViewSet` (list-only `GenericViewSet` with `ListModelMixin`) in `project/posts/views.py`, registered at `authors/<str:public_username>/certificates` in `project/app/router.py`, mirroring the author-post route.
- The public certificate exposure lives in the posts app too: `public_certificates()` in `project/posts/certificates.py` and `PublicCertificateSerializer` in `project/posts/serializers.py`; profiles imports them for the nested author-details certificates and the prefetch.
- Queryset resolves the `PublicProfile` by `public_username` (404 when missing) and returns `public_certificates().filter(person=author)`, ordered by `pk` and excluding certificates with an empty title.
- List items use `PublicCertificateListSerializer`, which extends `PublicCertificateSerializer` with `institution_image`, the URL of the issuing institution's image. The author detail response keeps its existing fields.
- Pagination uses the default DRF page-number pagination.
- `AllowAny` permission; write methods respond 405. No retrieve route is registered.

## Non-Goals

- Detail route for a single certificate or certificate identifiers.
- Ordering or filtering parameters.
- Removing the nested `certificates` field from the author details endpoint.
