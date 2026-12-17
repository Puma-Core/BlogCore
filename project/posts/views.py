from typing import cast

from django.conf import settings
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from posts.models import Post
from posts.query_set import PostQuerySet
from posts.serializers import PostDetailSerializer, PostListSerializer
from profiles.models import PublicProfile


_TRUTHY_VALUES = {"1", "true", "yes", "on"}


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
                draft=self._requests_drafts(author),
            ).select_related("author"),
        )
        if self.action == "list":
            return queryset.with_content_preview().order_by("pk")
        return queryset

    def _requests_drafts(self, author: PublicProfile) -> bool:
        requested = self.request.query_params.get("draft", "")
        if str(requested).lower() not in _TRUTHY_VALUES:
            return False
        user = self.request.user
        return bool(
            getattr(user, "is_authenticated", False)
            and getattr(user, "id", None) == author.user_id
        )

    def get_serializer_class(self):
        if self.action == "list":
            return PostListSerializer
        return PostDetailSerializer
