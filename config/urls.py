from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from opportunities.views import feed

urlpatterns = [
    path("", feed, name="inicio"),
    path("", include("accounts.urls")),
    path("oportunidades/", include("opportunities.urls")),
    path("atividade/", include("applications.urls")),
    path("mensagens/", include("conversations.urls")),
    path("perfil/", include("accounts.profile_urls")),
    path("administracao/", include("moderation.urls")),
    path("admin/", admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
