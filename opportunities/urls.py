from django.urls import path

from . import views

app_name = "opportunities"

urlpatterns = [
    path("", views.feed, name="list"),
    path("nova/", views.create, name="create"),
    path("<int:pk>/", views.detail, name="detail"),
    path("<int:pk>/editar/", views.edit, name="edit"),
    path("encerrar/", views.close, name="close"),
    path("excluir/", views.delete, name="delete"),
]
