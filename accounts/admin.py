from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm

from .models import User


class UserCreationAdminForm(AdminUserCreationForm):
    class Meta:
        model = User
        fields = ("email", "full_name")


class UserChangeAdminForm(UserChangeForm):
    class Meta:
        model = User
        fields = "__all__"


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    form = UserChangeAdminForm
    add_form = UserCreationAdminForm

    list_display = ("email", "full_name", "is_staff", "is_suspended", "date_joined")
    list_filter = ("is_staff", "is_suspended", "is_superuser")
    search_fields = ("email", "full_name")
    ordering = ("-date_joined",)
    # Suspender e reativar passam por /administracao/, que registra o motivo em ModerationAction.
    readonly_fields = ("is_suspended", "last_login", "date_joined")

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Perfil", {"fields": ("full_name", "photo", "headline", "location", "bio", "interests", "availability",
                               "work_format", "skills", "experience", "education", "certifications",
                               "portfolio_url", "linkedin_url", "github_url", "show_email")}),
        ("Acesso", {"fields": ("is_active", "is_suspended", "is_staff", "is_superuser", "groups",
                               "user_permissions")}),
        ("Datas", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("email", "full_name", "usable_password", "password1", "password2")}),
    )
