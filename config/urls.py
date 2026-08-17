from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from accounts.views import LoginView

from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),

    path(
        "api/auth/login/",
        LoginView.as_view(),
        name="token_obtain_pair"
    ),

    path(
        "api/auth/token/refresh/",
        TokenRefreshView.as_view(),
        name="token_refresh"
    ),

    path("api/grievances/", include("grievances.urls")),
    path("api/auth/", include("accounts.urls")),
    path("api/analytics/", include("analytics.urls")),
    path("api/public-works/", include("public_works.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
