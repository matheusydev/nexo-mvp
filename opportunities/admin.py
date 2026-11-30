from django.contrib import admin

from .models import Opportunity


@admin.register(Opportunity)
class OpportunityAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "modality", "category", "status", "created_at")
    list_filter = ("modality", "category", "status")
    search_fields = ("title", "description", "author__email", "author__full_name")
    list_select_related = ("author",)
    autocomplete_fields = ("author",)
    date_hierarchy = "created_at"
