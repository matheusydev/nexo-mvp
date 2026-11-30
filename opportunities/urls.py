from django.urls import path

from . import views

app_name = "opportunities"

urlpatterns = [
    path("", views.feed, name="list"),
    path("<int:pk>/", views.detail, name="detail"),
]
