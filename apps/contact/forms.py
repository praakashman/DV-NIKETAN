"""Contact form with server-side validation."""
from django import forms

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone", "subject", "message"]
        widgets = {
            "message": forms.Textarea(attrs={"rows": 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ["name", "email", "phone", "subject", "message"]:
            self.fields[name].widget.attrs.setdefault("class", "form-control")

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if len(name) < 2:
            raise forms.ValidationError("Please enter your full name.")
        if any(ch in name for ch in "<>{}"):
            raise forms.ValidationError("Name contains invalid characters.")
        return name

    def clean_subject(self):
        return self.cleaned_data["subject"].strip()[:200]

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) < 10:
            raise forms.ValidationError("Please write a slightly longer message (at least 10 characters).")
        return message
