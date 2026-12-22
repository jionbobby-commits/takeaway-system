from django.contrib import admin
from django.urls import include, path, re_path

from . import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", views.health, name="health"),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/", include("apps.dishes.urls")),
    path("api/v1/", include("apps.orders.urls")),
    path("api/v1/admin/", include("apps.accounts.admin_urls")),
    # 兜底必须最后：明确路由优先，未命中的 API 在开发/生产都返回 JSON 404。
    re_path(r"^api/", views.api_route_not_found),
]

handler404 = "takeaway_backend.views.api_not_found"
handler500 = "takeaway_backend.views.api_server_error"
