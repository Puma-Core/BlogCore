from django import forms

from .models import Certificate, publicly_titled_certificates

STUDY_LEVEL_LIST_ID = "certificate-study-levels"


class CertificateForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance._state.adding:
            for name in ("link", "study_level"):
                if name in self.fields and not getattr(self.instance, name):
                    self.fields[name].required = False

    class Meta:
        model = Certificate
        fields = ("institution", "person", "title", "study_level", "link", "description")
        widgets = {"study_level": forms.TextInput(attrs={"list": STUDY_LEVEL_LIST_ID})}
        help_texts = {"study_level": "Choose a suggested level or enter your own."}


def study_level_suggestion_context():
    return {
        "study_level_list_id": STUDY_LEVEL_LIST_ID,
        "study_level_suggestions": (
            publicly_titled_certificates()
            .exclude(study_level="")
            .order_by("study_level")
            .values_list("study_level", flat=True)
            .distinct()
        ),
    }
