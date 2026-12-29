from django.contrib import admin

from .models import Institution


@admin.register(Institution)
class InstitutionAdmin(admin.ModelAdmin):
    list_display = ("name", "address")
    list_select_related = ("address", "address__neighborhood")
    search_fields = ("name", "address__street")
