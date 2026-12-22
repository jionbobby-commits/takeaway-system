from django.urls import path

from takeaway_backend.api import api_error

from . import admin_views, views


def admin_dish_collection(request):
    if request.method == "GET":
        return admin_views.admin_dish_list(request)
    if request.method == "POST":
        return admin_views.admin_dish_create(request)
    return api_error(405, 40501, "请求方法不被允许", headers={"Allow": "GET, POST"})


def admin_category_collection(request):
    if request.method == "GET":
        return admin_views.admin_category_list(request)
    if request.method == "POST":
        return admin_views.admin_category_create(request)
    return api_error(405, 40501, "请求方法不被允许", headers={"Allow": "GET, POST"})


def admin_tag_collection(request):
    if request.method == "GET":
        return admin_views.admin_tag_list(request)
    if request.method == "POST":
        return admin_views.admin_tag_create(request)
    return api_error(405, 40501, "请求方法不被允许", headers={"Allow": "GET, POST"})

urlpatterns = [
    path("dishes/", views.dish_list, name="dish_list"),
    path("dishes/<int:dish_id>/", views.dish_detail, name="dish_detail"),
    path("categories/", views.category_list, name="categories"),
    path("tags/", views.tag_list, name="tag_list"),
    path("admin/dishes/", admin_dish_collection, name="admin_dish_list"),
    path("admin/dishes/<int:dish_id>/", admin_views.admin_dish_detail, name="admin_dish_detail"),
    path("admin/categories/", admin_category_collection, name="admin_category_list"),
    path("admin/tags/", admin_tag_collection, name="admin_tag_list"),
    path("admin/tags/<int:tag_id>/", admin_views.admin_tag_detail, name="admin_tag_detail"),
    path(
        "admin/categories/<int:category_id>/",
        admin_views.admin_category_detail,
        name="admin_category_detail",
    ),
]
