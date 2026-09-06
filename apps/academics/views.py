"""Public academics pages."""
from django.views.generic import TemplateView

from .models import Program, SchoolClass, Subject
from apps.school.models import Department


class AcademicsView(TemplateView):
    template_name = "academics/academics.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["programs"] = Program.objects.filter(is_active=True).prefetch_related("classes", "subjects")
        return ctx


class ProgramListView(TemplateView):
    template_name = "academics/programs.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["programs"] = Program.objects.filter(is_active=True).prefetch_related("classes", "subjects")
        return ctx


class ClassListView(TemplateView):
    template_name = "academics/classes.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        programs = Program.objects.filter(is_active=True).prefetch_related("classes")
        ctx["programs"] = programs
        ctx["standalone_classes"] = SchoolClass.objects.filter(is_active=True, program__isnull=True)
        return ctx


class SubjectListView(TemplateView):
    template_name = "academics/subjects.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["programs"] = Program.objects.filter(is_active=True).prefetch_related(
            "subjects"
        )
        ctx["subjects"] = Subject.objects.filter(is_active=True).select_related("program", "department")
        ctx["departments"] = Department.objects.filter(is_active=True)
        return ctx
