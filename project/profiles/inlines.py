from typing import cast

from django import forms
from django.contrib.admin import TabularInline
from django.contrib.admin.widgets import RelatedFieldWidgetWrapper
from django.utils.datastructures import MultiValueDict

from institutions.forms import CertificateForm
from institutions.models import Certificate
from profiles.models import (
    PublicProfileSocialNetwork,
    SocialNetworkInstance,
    VariableInstance,
)


def _missing_config_variables(instance):
    if instance is None or not instance.pk or not instance.config_id:
        return []

    existing_variable_ids = instance.variable_instances.values_list(
        "variable_id", flat=True
    )
    return instance.config.variables.exclude(pk__in=existing_variable_ids)


class VariableInstanceInlineFormSet(forms.BaseInlineFormSet):
    def __init__(self, *args, **kwargs):
        instance = kwargs.get("instance")
        initial = list(kwargs.get("initial") or [])
        initial.extend(
            {"variable": variable.pk}
            for variable in _missing_config_variables(instance)
        )
        kwargs["initial"] = initial
        super().__init__(*args, **kwargs)

    def get_form_kwargs(self, index):
        kwargs = super().get_form_kwargs(index)
        kwargs["social_network_instance"] = self.instance
        return kwargs


class VariableInstanceForm(forms.ModelForm):
    class Meta:
        model = VariableInstance
        fields = ("variable", "value")

    def __init__(self, *args, social_network_instance=None, **kwargs):
        super().__init__(*args, **kwargs)
        if (
            social_network_instance is not None
            and social_network_instance.config_id
        ):
            variable_field = cast(
                forms.ModelChoiceField,
                self.fields["variable"],
            )
            variable_field.queryset = (
                social_network_instance.config.variables.all()
            )
            widget = variable_field.widget
            widget.attrs["style"] = "pointer-events: none;"
            widget.attrs["tabindex"] = "-1"
            widget.can_add_related = False
            widget.can_change_related = False
            widget.can_delete_related = False
            widget.can_view_related = False

    def clean_variable(self):
        initial_variable = self.initial.get("variable")
        if initial_variable is None:
            return self.cleaned_data["variable"]
        initial_variable_id = getattr(initial_variable, "pk", initial_variable)
        variable_field = cast(
            forms.ModelChoiceField,
            self.fields["variable"],
        )
        if variable_field.queryset is None:
            return self.cleaned_data["variable"]
        return variable_field.queryset.get(pk=initial_variable_id)


class PublicProfileSocialNetworkInline(TabularInline):
    model = PublicProfileSocialNetwork
    extra = 0
    can_delete = False
    verbose_name_plural = "Public Profile"

    def get_formset(self, request, obj=None, **kwargs):
        formset = super().get_formset(request, obj, **kwargs)
        if obj is not None:
            getattr(formset.form, "base_fields")["social_network_instance"].queryset = SocialNetworkInstance.objects.filter(
                archived=False,
            )
        return formset


class PublicProfileCertificateFormSet(forms.BaseInlineFormSet):
    def add_fields(self, form, index):
        super().add_fields(form, index)
        # The profile in the URL, not the hidden input, owns each row.
        form.fields[self.fk.name].disabled = True
        cast(forms.ModelChoiceField, form.fields["id"]).queryset = self.get_queryset()

    def clean(self):
        if not self.management_form.is_valid():
            return  # Django reports invalid management fields before calling clean().

        # Django binds initial forms from this queryset, even on a delete.
        # Check the complete binding here because DELETE bypasses row errors.
        editable_ids = {certificate.pk for certificate in self.get_queryset()}
        initial_ids = [form.instance.pk for form in self.initial_forms]
        if (
            self.total_form_count() < self.initial_form_count()
            or self.initial_form_count() != len(editable_ids)
            or set(initial_ids) != editable_ids
            or self._has_mismatched_row_controls()
        ):
            raise forms.ValidationError(
                "The submitted certificate rows do not match this profile's editable certificates."
            )
        super().clean()

    def _has_mismatched_row_controls(self):
        initial_id_keys = {form.add_prefix("id") for form in self.initial_forms}
        initial_delete_keys = {form.add_prefix("DELETE") for form in self.initial_forms}
        delete_widget = forms.CheckboxInput()
        for key in self.data:
            if not key.startswith(f"{self.prefix}-"):
                continue
            if key.endswith("-id"):
                values = (
                    self.data.getlist(key)
                    if isinstance(self.data, MultiValueDict) else [self.data.get(key)]
                )
                if (key in initial_id_keys and len(values) != 1) or (
                    key not in initial_id_keys and any(values)
                ):
                    return True
            elif key.endswith("-DELETE") and key not in initial_delete_keys:
                if delete_widget.value_from_datadict(self.data, self.files, key):
                    return True
        return False

    def save_new(self, form, commit=True):
        form.instance.is_self_reported = True
        return super().save_new(form, commit=commit)


class PublicProfileCertificateInline(TabularInline):
    template = "admin/profiles/publicprofile/certificate_inline.html"
    model = Certificate
    fk_name = "person"
    fields = ("institution", "title", "study_level", "link", "description")
    form = CertificateForm
    formset = PublicProfileCertificateFormSet
    extra = 1
    verbose_name_plural = "Self-reported certificates"

    def get_queryset(self, request):
        # The default inline queryset checks global permissions without a profile.
        # This inline uses owner permissions; Django also filters by the saved parent.
        return Certificate.objects.filter(
            person__user_id=request.user.pk, is_self_reported=True,
        ).order_by("pk")

    def get_formset(self, request, obj=None, **kwargs):
        # Saved rows get a delete checkbox; Django's JavaScript removes extra rows.
        kwargs["can_delete_extra"] = False
        return super().get_formset(request, obj, **kwargs)

    def has_add_permission(self, request, obj=None):
        user = request.user
        return bool(
            obj is not None and obj.pk is not None
            and user.is_authenticated and user.is_active and user.is_staff
            and obj.user_id == user.pk
        )

    has_change_permission = has_add_permission
    has_view_permission = has_add_permission
    has_delete_permission = has_add_permission

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        field = super().formfield_for_dbfield(db_field, request, **kwargs)
        if field is not None and db_field.name == "institution" and isinstance(
            field.widget, RelatedFieldWidgetWrapper
        ):
            field.widget = field.widget.widget
        return field


class VariableInstanceInline(TabularInline):
    model = VariableInstance
    verbose_name_plural = "Variable Instances"
    form = VariableInstanceForm
    formset = VariableInstanceInlineFormSet

    can_delete = False
    validate_max = True

    def get_extra(self, request, obj=None, **kwargs):
        return len(_missing_config_variables(obj))

    def get_max_num(self, request, obj=None, **kwargs):
        if obj is None or not obj.config_id:
            return 0
        return obj.config.variables.count()

    def has_delete_permission(self, request, obj=None):
        return False

    class Media:
        css = {"all": ("profiles/variable_instance_inline.css",)}
