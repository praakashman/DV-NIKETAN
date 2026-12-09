"""Public academics pages."""
from django.views.generic import TemplateView

from .data import ACADEMIC_PROGRAMS, ACADEMIC_STAGES, CLASS_DIRECTORY, SUBJECT_FILTERS, SUBJECT_GROUPS


class AcademicsView(TemplateView):
    template_name = "academics/academics.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["stages"] = ACADEMIC_STAGES
        return ctx


class ProgramListView(TemplateView):
    template_name = "academics/programs.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["programs"] = ACADEMIC_PROGRAMS
        return ctx


class ClassListView(TemplateView):
    template_name = "academics/classes.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["classes"] = CLASS_DIRECTORY
        return ctx


class SubjectListView(TemplateView):
    template_name = "academics/subjects.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["subject_groups"] = SUBJECT_GROUPS
        ctx["subject_filters"] = SUBJECT_FILTERS
        return ctx
