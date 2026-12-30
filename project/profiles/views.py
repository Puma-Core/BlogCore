from django.conf import settings
from django.db.models import Prefetch
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, viewsets
from rest_framework.permissions import AllowAny

from profiles.models import PublicProfile
from profiles.serializers import (
    PublicCertificateSerializer,
    PublicProfileSerializer,
    public_certificates,
)


@extend_schema(exclude=settings.ENVIRONMENT == 'production')
class PublicProfileViewSet(mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = PublicProfile.objects.prefetch_related(
        Prefetch("certificates", queryset=public_certificates(), to_attr="public_certificates")
    )
    serializer_class = PublicProfileSerializer
    lookup_field = "public_username"


@extend_schema(exclude=settings.ENVIRONMENT == 'production')
class PublicProfileCertificateViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    permission_classes = (AllowAny,)
    serializer_class = PublicCertificateSerializer

    def get_queryset(self):
        author = get_object_or_404(
            PublicProfile,
            public_username=self.kwargs["public_username"],
        )
        return public_certificates().filter(person=author)
