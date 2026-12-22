"""管理员查看用户启停状态、统计；不返回密码哈希等敏感字段。"""
import json

from django.contrib.auth import get_user_model
from django.utils import timezone

from takeaway_backend.api import is_admin_user, api_admin_required, api_error, api_methods, ok

from apps.dishes.models import Category, Dish, Tag
from apps.dishes.views import _paginate, _read_pagination, _utc_z
from apps.orders.models import Order

User = get_user_model()


def _serialize_admin_user(user):
    return {
        "id": user.id,
        "username": user.username,
        "is_active": user.is_active,
        "is_admin": is_admin_user(user),
        "is_staff": user.is_staff,
        "is_superuser": user.is_superuser,
        "date_joined": _utc_z(user.date_joined),
    }


def _read_json_object(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, api_error(400, 40001, "请求体不是有效的 JSON")
    if not isinstance(payload, dict):
        return None, api_error(400, 40001, "请求体必须是 JSON 对象")
    return payload, None


@api_methods("GET")
@api_admin_required
def admin_user_list(request):
    page, page_size, error = _read_pagination(request)
    if error:
        return error
    queryset = User.objects.all().order_by("id")
    keyword = request.GET.get("keyword")
    if keyword is not None and keyword.strip():
        queryset = queryset.filter(username__icontains=keyword.strip())
    return ok(_paginate(queryset, page, page_size, _serialize_admin_user))


@api_methods("GET", "PATCH")
@api_admin_required
def admin_user_detail(request, user_id):
    try:
        account = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return api_error(404, 40405, "用户不存在", errors={"id": ["未找到"]})
    if request.method == "GET":
        return ok(_serialize_admin_user(account))
    payload, error_response = _read_json_object(request)
    if error_response is not None:
        return error_response
    unknown = sorted(set(payload) - {"is_active"})
    if unknown or "is_active" not in payload:
        return api_error(400, 40001, "参数校验失败", errors={"is_active": ["仅允许修改 is_active，且该字段必填"]})
    if type(payload["is_active"]) is not bool:
        return api_error(400, 40001, "参数校验失败", errors={"is_active": ["is_active 必须是布尔值"]})
    new_state = payload["is_active"]
    if account.pk == request.user.pk and not new_state:
        return api_error(400, 40001, "不能停用当前登录的管理员账号", errors={"is_active": ["不能停用自己"]})
    if account.is_superuser and not request.user.is_superuser:
        return api_error(403, 40300, "只有超级管理员可以修改超级管理员账号")
    account.is_active = new_state
    account.save(update_fields=["is_active"])
    return ok(_serialize_admin_user(account), message="用户状态已更新")


@api_methods("GET")
@api_admin_required
def admin_stats(request):
    return ok({
        "dishes": Dish.objects.count(),
        "categories": Category.objects.count(),
        "tags": Tag.objects.count(),
        "orders": Order.objects.count(),
        "users": User.objects.count(),
        "pending_orders": Order.objects.filter(status=Order.PENDING).count(),
    })
