from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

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


# Fotos de perfil. `static()` só funciona com DEBUG ligado; aqui o Django serve também em produção,
# só para usuários logados (LoginRequiredMiddleware). Exige disco persistente no servidor; para
# escalar, trocar o storage "default" por um armazenamento de objetos (ex.: Supabase Storage).
urlpatterns += [
    re_path(rf"^{settings.MEDIA_URL.lstrip('/')}(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
]
