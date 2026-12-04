from django.urls import path

from . import views

app_name = "conversations"

urlpatterns = [
    path("", views.inbox, name="list"),
    path("<int:pk>/", views.detail, name="detail"),
    path("<int:pk>/mensagens/", views.messages, name="messages"),
]
