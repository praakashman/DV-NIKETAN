"""Admission public views — info page and online application form."""
from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import AdmissionApplicationForm
from .models import AdmissionFaq, AdmissionInformation


def _sections():
    return {s.section: s.body for s in AdmissionInformation.objects.all()}


def admission_info(request):
    """Admission landing page: information, eligibility, dates, fees, FAQ."""
    sections = _sections()
    return render(
        request,
        "admissions/info.html",
        {
            "sections": sections,
            "faqs": AdmissionFaq.objects.filter(is_active=True),
        },
    )


def admission_apply(request):
    """Online application form — creates an AdmissionApplication."""
    if request.method == "POST":
        form = AdmissionApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save()
            messages.success(
                request,
                f"Your admission application has been submitted successfully. "
                f"Your reference number is {application.reference_no}.",
            )
            return redirect("admissions:apply_success", reference=application.reference_no)
        messages.error(request, "Please correct the highlighted errors and try again.")
    else:
        form = AdmissionApplicationForm()
    return render(request, "admissions/apply.html", {"form": form, "sections": _sections()})


def admission_apply_success(request, reference):
    """Confirmation page carrying the reference number (no private data)."""
    return render(request, "admissions/success.html", {"reference": reference})
