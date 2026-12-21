"""config 项目的总路由。

这里只负责「分线」：把不同前缀的请求转发给对应的 App 路由。
具体每个 App 内部的 URL，在各 App 自己的 urls.py 里维护，避免四人互相冲突。
"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    # 菜品模块（今天重点：菜品查询 API）
    path('api/', include('apps.dishes.urls')),
    # 预留：用户模块、订单模块，后续接入时在这里新增一行 include 即可
    # path('api/', include('apps.users.urls')),
    # path('api/', include('apps.orders.urls')),
]
