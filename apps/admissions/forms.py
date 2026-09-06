"""Admission application form with server-side validation."""
from django import forms

from .models import AdmissionApplication


class AdmissionApplicationForm(forms.ModelForm):
    class Meta:
        model = AdmissionApplication
        fields = [
            "full_name",
            "date_of_birth",
            "gender",
            "address",
            "guardian_name",
            "guardian_phone",
            "email",
            "class_applied",
            "previous_school",
            "documents",
            "message",
        ]
        widgets = {
            "date_of_birth": forms.DateInput(attrs={"type": "date"}),
            "message": forms.Textarea(attrs={"rows": 3}),
            "address": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ["full_name", "guardian_name", "address", "message", "previous_school"]:
            self.fields[name].widget.attrs.setdefault("class", "form-control")
        self.fields["class_applied"].widget.attrs.setdefault("class", "form-select")
        for name in ["date_of_birth", "gender", "guardian_phone", "email", "documents"]:
            self.fields[name].widget.attrs.setdefault("class", "form-control")
        for name in ["full_name", "date_of_birth", "gender", "address", "guardian_name", "guardian_phone", "class_applied"]:
            self.fields[name].required = True

    def clean_guardian_phone(self):
        phone = self.cleaned_data["guardian_phone"].strip()
        digits = "".join(ch for ch in phone if ch.isdigit())
        if len(digits) < 7 or len(digits) > 15:
            raise forms.ValidationError("Enter a valid phone number (7–15 digits).")
        return phone

    def clean_email(self):
        email = self.cleaned_data.get("email", "").strip().lower()
        return email

    def clean_documents(self):
        doc = self.cleaned_data.get("documents")
        if doc and doc.size > 10 * 1024 * 1024:
            raise forms.ValidationError("Document too large — maximum size is 10 MB.")
        return doc
