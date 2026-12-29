from django.contrib import admin

from .models import Certificate, Institution


@admin.register(Institution)
class InstitutionAdmin(admin.ModelAdmin):
    list_display = ("name", "address")
    list_select_related = ("address", "address__neighborhood")
    search_fields = ("name", "address__street")


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ("id", "institution", "person")
    readonly_fields = ("is_self_reported",)
    list_select_related = ("institution", "person")
    search_fields = ("institution__name", "person__public_username")
