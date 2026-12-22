"""原生 Django JSON API 的小型公共助手：统一响应、错误、鉴权装饰器。"""
from functools import wraps

from django.http import JsonResponse


def ok(data=None, message="ok", status=200):
    """成功响应统一结构：{code: 0, message: "ok", data: ...}。"""
    return JsonResponse(
        {"code": 0, "message": message, "data": data},
        status=status,
        json_dumps_params={"ensure_ascii": False},
    )


def api_error(status, code, message, errors=None, headers=None):
    """错误响应；errors 只在需要字段级说明时出现。"""
    body = {"code": code, "message": message}
    if errors:
        body["errors"] = errors
    return JsonResponse(
        body,
        status=status,
        headers=headers,
        json_dumps_params={"ensure_ascii": False},
    )


def api_methods(*methods):
    """限制 HTTP 方法，并把 405 也转换成统一 JSON。"""

    def decorator(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if request.method not in methods:
                return api_error(
                    405,
                    40501,
                    "请求方法不被允许",
                    headers={"Allow": ", ".join(methods)},
                )
            return view(request, *args, **kwargs)

        return wrapped

    return decorator


def api_login_required(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        user = request.user
        if not user.is_authenticated or not user.is_active:
            return api_error(401, 40100, "请先登录")
        return view(request, *args, **kwargs)

    return wrapped


def is_admin_user(user):
    """沿用 Django 自带用户体系：启用中的 staff 或 superuser 才是管理员。"""
    return bool(
        user.is_authenticated
        and user.is_active
        and (user.is_staff or user.is_superuser)
    )


def api_admin_required(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        user = request.user
        if not user.is_authenticated or not user.is_active:
            return api_error(401, 40100, "请先登录")
        if not is_admin_user(user):
            return api_error(403, 40300, "需要管理员权限")
        return view(request, *args, **kwargs)

    return wrapped
