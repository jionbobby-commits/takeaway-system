from django.urls import path

from . import views

urlpatterns = [
    path("orders/", views.order_collection, name="order_list"),
    path("orders/<int:order_id>/", views.order_detail, name="order_detail"),
    path("orders/<int:order_id>/cancel/", views.order_cancel, name="order_cancel"),
    path("orders/<int:order_id>/confirm/", views.order_confirm, name="order_confirm"),
    path("admin/orders/", views.admin_order_collection, name="admin_order_list"),
    path("admin/orders/<int:order_id>/", views.admin_order_detail, name="admin_order_detail"),
    path("admin/orders/<int:order_id>/accept/", views.admin_order_accept, name="admin_order_accept"),
    path("admin/orders/<int:order_id>/deliver/", views.admin_order_deliver, name="admin_order_deliver"),
    path("admin/orders/<int:order_id>/complete/", views.admin_order_complete, name="admin_order_complete"),
    path("admin/orders/<int:order_id>/cancel/", views.admin_order_cancel, name="admin_order_cancel"),
]
