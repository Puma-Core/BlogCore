from typing import cast

from django.conf import settings
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.request import Request

from posts.certificates import public_certificates
from posts.models import Post
from posts.query_set import PostQuerySet
from posts.serializers import (
    PostDetailSerializer,
    PostListSerializer,
    PublicCertificateListSerializer,
)
from profiles.models import PublicProfile

DEFAULT_LIST_ORDERING = ("-published_at", "-pk")
LIST_ORDERINGS = (
    "created_at",
    "-created_at",
    "title",
    "-title",
    "published_at",
    "-published_at",
)
ORDERING_ERROR = (
    "Ordering must be one of: created_at, -created_at, title, -title, "
    "published_at, -published_at."
)


@extend_schema(exclude=settings.ENVIRONMENT == 'production')
class PublicProfilePostViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = (AllowAny,)
    lookup_field = "unique_name"
    lookup_value_converter = "slug"

    def get_queryset(self):
        author = get_object_or_404(
            PublicProfile,
            public_username=self.kwargs["public_username"],
        )
        queryset = cast(
            PostQuerySet,
            Post.objects.filter(
                author=author,
                draft=False,
            ).select_related("author"),
        )
        if self.action == "list":
            return queryset.with_content_preview().order_by(*self.get_ordering())
        return queryset

    def get_ordering(self) -> tuple[str, ...]:
        request = cast(Request, self.request)
        ordering = request.query_params.get("ordering")
        if ordering is None:
            return DEFAULT_LIST_ORDERING
        if ordering not in LIST_ORDERINGS:
            raise ValidationError({"ordering": ORDERING_ERROR})
        return (ordering,)

    def get_serializer_class(self):
        if self.action == "list":
            return PostListSerializer
        return PostDetailSerializer


@extend_schema(exclude=settings.ENVIRONMENT == 'production')
class PublicProfileCertificateViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    permission_classes = (AllowAny,)
    serializer_class = PublicCertificateListSerializer

    def get_queryset(self):
        author = get_object_or_404(
            PublicProfile,
            public_username=self.kwargs["public_username"],
        )
        return public_certificates().filter(person=author)
