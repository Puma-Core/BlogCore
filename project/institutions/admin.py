from django.contrib import admin

from .forms import CertificateForm, study_level_suggestion_context
from .models import Certificate, Institution


@admin.register(Institution)
class InstitutionAdmin(admin.ModelAdmin):
    list_display = ("name", "address")
    list_select_related = ("address", "address__neighborhood")
    search_fields = ("name", "address__street")


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    form = CertificateForm
    list_display = ("id", "institution", "person")
    readonly_fields = ("is_self_reported",)
    list_select_related = ("institution", "person")
    search_fields = ("institution__name", "person__public_username")

    def render_change_form(
        self, request, context, add=False, change=False, form_url="", obj=None
    ):
        if "study_level" in context["adminform"].form.fields:
            context.update(study_level_suggestion_context())
        return super().render_change_form(request, context, add, change, form_url, obj)
