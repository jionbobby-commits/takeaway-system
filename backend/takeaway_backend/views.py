import logging

from django.http import JsonResponse
from django.views.csrf import csrf_failure as django_csrf_failure
from django.views.defaults import page_not_found, server_error

from .api import api_error

logger = logging.getLogger(__name__)


def health(request):
    """第一天健康检查：保留裸 JSON 格式，其他业务接口使用统一结构。"""
    return JsonResponse({"status": "ok", "message": "Takeaway System Backend Running"})


def api_route_not_found(request):
    """匹配未定义的 API 地址；即使 DEBUG=True 也保持统一 JSON。"""
    return api_error(404, 40400, "接口不存在")


def api_not_found(request, exception):
    if request.path.startswith("/api/"):
        return api_error(404, 40400, "接口不存在")
    return page_not_found(request, exception)


def api_server_error(request):
    if request.path.startswith("/api/"):
        return api_error(500, 50001, "服务器内部错误")
    return server_error(request)


def csrf_failure(request, reason=""):
    """API 写请求缺 CSRF 时返回 JSON；Django 管理后台仍使用默认页面。"""
    if request.path.startswith("/api/"):
        logger.warning("CSRF rejected API request: %s %s (%s)", request.method, request.path, reason)
        return api_error(403, 40301, "CSRF 校验失败，请获取新的 CSRF Token 后重试")
    return django_csrf_failure(request, reason=reason)
