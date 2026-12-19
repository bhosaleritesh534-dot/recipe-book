from django.conf import settings
from django.urls import include, path, re_path
from django.views.static import serve

urlpatterns = [
    path("", include("recipes_app.urls")),
    # Recipe photos (works with DEBUG on or off).
    # Recipe PDFs are NOT public: they open only through the login-protected /view/ page.
    re_path(r"^media/img/(?P<path>.*)$", serve,
            {"document_root": settings.MEDIA_ROOT / "img"}),
]