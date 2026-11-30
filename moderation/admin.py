from django.contrib import admin

from .models import ModerationAction, Report


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ("opportunity_title", "reporter", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("opportunity_title", "reason", "reporter__email", "reporter__full_name")
    list_select_related = ("reporter",)
    autocomplete_fields = ("opportunity", "reporter")
    readonly_fields = ("opportunity_title", "created_at")


@admin.register(ModerationAction)
class ModerationActionAdmin(admin.ModelAdmin):
    """Histórico de auditoria: só leitura."""

    list_display = ("created_at", "kind", "staff", "user", "opportunity_title")
    list_filter = ("kind",)
    search_fields = ("reason", "opportunity_title", "user__email", "staff__email")
    list_select_related = ("staff", "user")
    date_hierarchy = "created_at"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
