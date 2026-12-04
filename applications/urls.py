from django.urls import path

from . import views

app_name = "applications"

urlpatterns = [
    path("", views.activity, name="activity"),
    path("candidatar/", views.apply, name="apply"),
    path("decidir/", views.decide, name="decide"),
]
