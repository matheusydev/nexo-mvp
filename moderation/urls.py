from django.urls import path

from . import views

app_name = "moderation"

urlpatterns = [
    path("", views.index, name="index"),
    path("denunciar/", views.report, name="report"),
    path("suspender/", views.suspend, name="suspend"),
    path("reativar/", views.reactivate, name="reactivate"),
    path("remover/", views.remove, name="remove"),
    path("descartar/", views.dismiss, name="dismiss"),
]
