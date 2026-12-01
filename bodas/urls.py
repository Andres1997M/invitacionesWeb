from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

urlpatterns = [
    path(settings.DJANGO_ADMIN_PATH, admin.site.urls),
    path("", include("invitaciones.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

handler404 = "invitaciones.views.pagina_no_encontrada"
