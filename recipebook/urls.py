from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

urlpatterns = [
    path("", include("recipes_app.urls")),
]

# Recipe photos are served from /media/img/.
# Recipe PDFs are NOT public: they open only through the login-protected /view/ page.
if settings.DEBUG:
    urlpatterns += static("/media/img/", document_root=settings.MEDIA_ROOT / "img")
