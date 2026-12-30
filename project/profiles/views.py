from django.conf import settings
from django.db.models import Prefetch
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, viewsets

from posts.certificates import public_certificates
from profiles.models import PublicProfile
from profiles.serializers import PublicProfileSerializer


@extend_schema(exclude=settings.ENVIRONMENT == 'production')
class PublicProfileViewSet(mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = PublicProfile.objects.prefetch_related(
        Prefetch("certificates", queryset=public_certificates(), to_attr="public_certificates")
    )
    serializer_class = PublicProfileSerializer
    lookup_field = "public_username"

