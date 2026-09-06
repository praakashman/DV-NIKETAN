"""Public views for school content: About and its sub-pages, teachers and
staff listings with detail pages."""
from django.views.generic import DetailView, TemplateView

from .models import Achievement, ContactInformation, Infrastructure, MissionVision, PrincipalMessage, Staff, Teacher


class AboutView(TemplateView):
    template_name = "school/about.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update(
            {
                "achievements": Achievement.objects.filter(is_active=True)[:6],
                "infrastructures": Infrastructure.objects.filter(is_active=True),
                "mission": MissionVision.objects.filter(kind=MissionVision.KIND_MISSION, is_active=True).first(),
                "vision": MissionVision.objects.filter(kind=MissionVision.KIND_VISION, is_active=True).first(),
            }
        )
        return ctx


class PrincipalMessageView(TemplateView):
    template_name = "school/principal_message.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["principal_message"] = (
            PrincipalMessage.objects.filter(is_active=True).order_by("-updated_at").first()
        )
        return ctx


class MissionView(TemplateView):
    template_name = "school/mission.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["missions"] = MissionVision.objects.filter(kind=MissionVision.KIND_MISSION, is_active=True)
        ctx["values"] = MissionVision.objects.filter(kind=MissionVision.KIND_VALUES, is_active=True)
        return ctx


class VisionView(TemplateView):
    template_name = "school/vision.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["visions"] = MissionVision.objects.filter(kind=MissionVision.KIND_VISION, is_active=True)
        return ctx


class HistoryView(TemplateView):
    template_name = "school/history.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["milestones"] = Achievement.objects.filter(is_active=True).order_by("year", "order")
        return ctx


class AchievementsView(TemplateView):
    template_name = "school/achievements.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["achievements"] = Achievement.objects.filter(is_active=True)
        return ctx


class TeacherListView(TemplateView):
    template_name = "school/teacher_list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        teachers = Teacher.objects.active().select_related("department").prefetch_related("subjects")
        ctx["teachers"] = teachers
        ctx["departments"] = set(t.department for t in teachers if t.department)
        return ctx


class TeacherDetailView(DetailView):
    model = Teacher
    template_name = "school/teacher_detail.html"
    context_object_name = "teacher"

    def get_queryset(self):
        return Teacher.objects.active().select_related("department").prefetch_related("subjects")


class StaffListView(TemplateView):
    template_name = "school/staff_list.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["staff_members"] = Staff.objects.active().select_related("department")
        return ctx


class StaffDetailView(DetailView):
    model = Staff
    template_name = "school/staff_detail.html"
    context_object_name = "staff_member"

    def get_queryset(self):
        return Staff.objects.active().select_related("department")
