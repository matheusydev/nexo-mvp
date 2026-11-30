from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("", views.profile, name="profile"),
    path("editar/", views.profile_edit, name="profile_edit"),
    path("<int:pk>/", views.profile_detail, name="profile_detail"),
]
