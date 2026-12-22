import logging

from .api import api_error

logger = logging.getLogger(__name__)


class ApiExceptionMiddleware:
    """API 未捕获异常统一返回脱敏 500 JSON；详细堆栈仅写服务器日志。"""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_exception(self, request, exception):
        """Django 在视图抛出异常后调用旧式钩子；此处处理 API，其他路径交回默认流程。"""
        if not request.path.startswith("/api/"):
            return None
        logger.error(
            "Unhandled API exception: %s %s", request.method, request.path,
            exc_info=(type(exception), exception, exception.__traceback__),
        )
        return api_error(500, 50001, "服务器内部错误")
