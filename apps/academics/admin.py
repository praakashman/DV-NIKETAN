"""Admin for the academics app."""
from django.contrib import admin

from .models import Program, SchoolClass, Subject


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ("name", "display_order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    ordering = ("display_order", "name")


@admin.register(SchoolClass)
class SchoolClassAdmin(admin.ModelAdmin):
    list_display = ("name", "program", "display_order", "is_active")
    list_filter = ("program", "is_active")
    search_fields = ("name",)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "program", "department", "is_active")
    list_filter = ("program", "department", "is_active")
    search_fields = ("name", "code", "description")
    ordering = ("display_order", "name")
