from django.urls import path

from . import admin_views

urlpatterns = [
    path("users/", admin_views.admin_user_list, name="admin_user_list"),
    path("users/<int:user_id>/", admin_views.admin_user_detail, name="admin_user_detail"),
    path("stats/", admin_views.admin_stats, name="admin_stats"),
]
