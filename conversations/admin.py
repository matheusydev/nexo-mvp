from django.contrib import admin

from .models import Conversation, Message


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    fields = ("sender", "body", "created_at", "read_at")
    readonly_fields = ("created_at",)
    autocomplete_fields = ("sender",)


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ("__str__", "created_at")
    search_fields = ("application__user__email", "application__opportunity__title")
    list_select_related = ("application__user", "application__opportunity")
    # A conversa nasce com a candidatura (conversations.models.create_conversation).
    readonly_fields = ("application", "created_at")
    inlines = (MessageInline,)

    def has_add_permission(self, request):
        return False
