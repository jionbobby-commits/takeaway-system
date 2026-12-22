"""订单接口：下单使用后端计价和价格快照，用户仅能访问本人订单。"""
import json
import re
import secrets
from decimal import Decimal

from django.db import IntegrityError, transaction
from django.db.models import Q
from django.utils import timezone

from takeaway_backend.api import (
    api_admin_required,
    api_error,
    api_login_required,
    api_methods,
    ok,
)

from apps.dishes.models import Dish
from apps.dishes.views import _paginate, _read_pagination, _utc_z

from .models import Order, OrderItem

MAX_TOTAL = Decimal("100000000.00")
PHONE_RE = re.compile(r"^[0-9+\- ]{6,20}$")
CREATE_FIELDS = {"items", "recipient", "phone", "address", "remark"}
ACTION_STATUS = {"accept": "accepted", "deliver": "delivering", "complete": "completed", "cancel": "cancelled"}


def order_to_dict(order):
    return {
        "id": order.id,
        "order_no": order.order_no,
        "user_id": order.user_id,
        "username": order.user.username,
        "status": order.status,
        "total_amount": f"{order.total_amount:.2f}",
        "recipient": order.recipient,
        "phone": order.phone,
        "address": order.address,
        "remark": order.remark,
        "created_at": _utc_z(order.created_at),
        "updated_at": _utc_z(order.updated_at),
        "accepted_at": _utc_z(order.accepted_at) if order.accepted_at else None,
        "delivering_at": _utc_z(order.delivering_at) if order.delivering_at else None,
        "completed_at": _utc_z(order.completed_at) if order.completed_at else None,
        "cancelled_at": _utc_z(order.cancelled_at) if order.cancelled_at else None,
        "items": [
            {
                "id": item.id,
                "dish_id": item.dish_id,
                "dish_name": item.dish_name,
                "unit_price": f"{item.unit_price:.2f}",
                "quantity": item.quantity,
                "subtotal": f"{item.subtotal:.2f}",
            }
            for item in order.items.all()
        ],
    }


def _read_json_object(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, api_error(400, 40001, "请求体不是有效的 JSON")
    if not isinstance(payload, dict):
        return None, api_error(400, 40001, "请求体必须是 JSON 对象")
    return payload, None


def _invalid(errors):
    return api_error(400, 40001, "参数校验失败", errors=errors)


def _validate_create(payload):
    errors = {}
    for field in sorted(set(payload) - CREATE_FIELDS):
        errors[field] = ["不支持该字段；订单金额与状态由服务端决定"]
    for field in ("items", "recipient", "phone", "address"):
        if field not in payload:
            errors[field] = ["该字段必填"]

    cleaned_items = []
    raw_items = payload.get("items")
    if "items" in payload:
        if not isinstance(raw_items, list) or not 1 <= len(raw_items) <= 50:
            errors["items"] = ["items 必须是包含 1 到 50 项的数组"]
        else:
            messages = []
            seen = set()
            for index, raw in enumerate(raw_items, start=1):
                if not isinstance(raw, dict):
                    messages.append(f"第 {index} 项必须是对象")
                    continue
                extra = sorted(set(raw) - {"dish_id", "quantity"})
                if extra:
                    messages.append(f"第 {index} 项仅允许 dish_id 和 quantity，价格由服务端计算")
                    continue
                dish_id = raw.get("dish_id")
                quantity = raw.get("quantity")
                if type(dish_id) is not int or dish_id <= 0:
                    messages.append(f"第 {index} 项 dish_id 必须是正整数")
                if type(quantity) is not int or not 1 <= quantity <= 99:
                    messages.append(f"第 {index} 项 quantity 必须是 1 到 99 的整数")
                if type(dish_id) is int and dish_id > 0 and type(quantity) is int and 1 <= quantity <= 99:
                    if dish_id in seen:
                        messages.append(f"第 {index} 项 dish_id 重复")
                    else:
                        seen.add(dish_id)
                        cleaned_items.append({"dish_id": dish_id, "quantity": quantity})
            if messages:
                errors["items"] = messages

    def text_field(field, label, max_length, required=True):
        if field not in payload:
            return ""
        raw = payload[field]
        if not isinstance(raw, str):
            errors[field] = [f"{label}必须是字符串"]
            return ""
        value = raw.strip()
        if required and not value:
            errors[field] = [f"{label}不能为空"]
        elif len(value) > max_length:
            errors[field] = [f"{label}不能超过 {max_length} 个字符"]
        return value

    recipient = text_field("recipient", "收货人", 50)
    phone = text_field("phone", "收货电话", 20)
    address = text_field("address", "收货地址", 255)
    remark = text_field("remark", "订单备注", 500, required=False)
    if phone and not PHONE_RE.fullmatch(phone):
        errors["phone"] = ["收货电话只能包含数字、空格、加号或连字符，长度 6 到 20"]
    if errors:
        return None, errors
    return {"items": cleaned_items, "recipient": recipient, "phone": phone, "address": address, "remark": remark}, None


def _new_order_no():
    return "TK" + timezone.localtime().strftime("%Y%m%d%H%M%S") + secrets.token_hex(3).upper()


@api_methods("GET")
@api_login_required
def order_list(request):
    page, page_size, error = _read_pagination(request)
    if error:
        return error
    queryset = Order.objects.filter(user=request.user).select_related("user").prefetch_related("items")
    status = request.GET.get("status")
    if status is not None:
        valid_statuses = {key for key, _ in Order.STATUS_CHOICES}
        if status not in valid_statuses:
            return _invalid({"status": ["订单状态筛选值无效"]})
        queryset = queryset.filter(status=status)
    queryset = queryset.order_by("-created_at", "-id")
    return ok(_paginate(queryset, page, page_size, order_to_dict))


@api_methods("POST")
@api_login_required
def order_create(request):
    payload, error_response = _read_json_object(request)
    if error_response is not None:
        return error_response
    cleaned, errors = _validate_create(payload)
    if errors:
        return _invalid(errors)

    quantities = {item["dish_id"]: item["quantity"] for item in cleaned["items"]}
    dishes = {dish.id: dish for dish in Dish.objects.filter(pk__in=quantities)}
    missing = [dish_id for dish_id in quantities if dish_id not in dishes]
    unavailable = [dish_id for dish_id in quantities if dish_id in dishes and not dishes[dish_id].is_available]
    if missing or unavailable:
        messages = []
        if missing:
            messages.append("包含不存在的菜品")
        if unavailable:
            messages.append("包含已下架的菜品")
        return _invalid({"items": messages})

    snapshots = []
    total = Decimal("0.00")
    for dish_id, quantity in quantities.items():
        dish = dishes[dish_id]
        subtotal = (dish.price * quantity).quantize(Decimal("0.01"))
        total += subtotal
        snapshots.append(OrderItem(order=None, dish=dish, dish_name=dish.name, unit_price=dish.price, quantity=quantity, subtotal=subtotal))
    if total >= MAX_TOTAL:
        return _invalid({"items": ["订单总金额超出上限"]})

    order = None
    for _ in range(5):
        try:
            with transaction.atomic():
                order = Order.objects.create(user=request.user, order_no=_new_order_no(), total_amount=total, recipient=cleaned["recipient"], phone=cleaned["phone"], address=cleaned["address"], remark=cleaned["remark"])
                for item in snapshots:
                    item.order = order
                OrderItem.objects.bulk_create(snapshots)
            break
        except IntegrityError:
            order = None
    if order is None:
        return api_error(500, 50001, "订单号生成失败，请稍后重试")
    order = Order.objects.select_related("user").prefetch_related("items").get(pk=order.pk)
    return ok(order_to_dict(order), message="下单成功", status=201)


def _owner_order(request, order_id):
    try:
        return Order.objects.select_related("user").prefetch_related("items").get(pk=order_id, user=request.user)
    except Order.DoesNotExist:
        return None


def _not_found():
    return api_error(404, 40410, "订单不存在")


@api_methods("GET")
@api_login_required
def order_detail(request, order_id):
    order = _owner_order(request, order_id)
    if order is None:
        return _not_found()
    return ok(order_to_dict(order))


def _owner_action(request, order_id, action):
    now = timezone.now()
    with transaction.atomic():
        try:
            order = Order.objects.select_for_update().select_related("user").get(pk=order_id, user=request.user)
        except Order.DoesNotExist:
            return _not_found()
        if action == "cancel" and order.status == Order.PENDING:
            order.status = Order.CANCELLED
            order.cancelled_at = now
            message = "订单已取消"
        elif action == "confirm" and order.status == Order.DELIVERING:
            order.status = Order.COMPLETED
            order.completed_at = now
            message = "已确认收货"
        else:
            return api_error(409, 40910, "订单状态不允许该操作")
        order.save(update_fields=["status", "updated_at", "cancelled_at" if action == "cancel" else "completed_at"])
    order = Order.objects.select_related("user").prefetch_related("items").get(pk=order.pk)
    return ok(order_to_dict(order), message=message)


@api_methods("POST")
@api_login_required
def order_cancel(request, order_id):
    return _owner_action(request, order_id, "cancel")


@api_methods("POST")
@api_login_required
def order_confirm(request, order_id):
    return _owner_action(request, order_id, "confirm")


def _admin_order_queryset():
    return Order.objects.select_related("user").prefetch_related("items").order_by("-created_at", "-id")


@api_methods("GET")
@api_admin_required
def admin_order_list(request):
    page, page_size, error = _read_pagination(request)
    if error:
        return error
    queryset = _admin_order_queryset()
    status = request.GET.get("status")
    if status is not None:
        valid_statuses = {key for key, _ in Order.STATUS_CHOICES}
        if status not in valid_statuses:
            return _invalid({"status": ["订单状态筛选值无效"]})
        queryset = queryset.filter(status=status)
    keyword = request.GET.get("keyword")
    if keyword is not None and keyword.strip():
        key = keyword.strip()
        queryset = queryset.filter(Q(order_no__icontains=key) | Q(user__username__icontains=key) | Q(recipient__icontains=key) | Q(phone__icontains=key))
    return ok(_paginate(queryset, page, page_size, order_to_dict))


@api_methods("GET")
@api_admin_required
def admin_order_detail(request, order_id):
    try:
        order = _admin_order_queryset().get(pk=order_id)
    except Order.DoesNotExist:
        return _not_found()
    return ok(order_to_dict(order))


def _admin_action(request, order_id, action):
    target = ACTION_STATUS[action]
    now = timezone.now()
    allowed = {
        "accept": {Order.PENDING},
        "deliver": {Order.ACCEPTED},
        "complete": {Order.DELIVERING},
        "cancel": {Order.PENDING},
    }
    with transaction.atomic():
        try:
            order = Order.objects.select_for_update().get(pk=order_id)
        except Order.DoesNotExist:
            return _not_found()
        if order.status not in allowed[action]:
            return api_error(409, 40910, "订单状态不允许该操作")
        order.status = target
        timestamp_field = {"accepted": "accepted_at", "delivering": "delivering_at", "completed": "completed_at", "cancelled": "cancelled_at"}[target]
        setattr(order, timestamp_field, now)
        order.save(update_fields=["status", "updated_at", timestamp_field])
    order = _admin_order_queryset().get(pk=order.pk)
    messages = {"accept": "已接单", "deliver": "已开始配送", "complete": "订单已完成", "cancel": "订单已取消"}
    return ok(order_to_dict(order), message=messages[action])


@api_methods("POST")
@api_admin_required
def admin_order_accept(request, order_id):
    return _admin_action(request, order_id, "accept")


@api_methods("POST")
@api_admin_required
def admin_order_deliver(request, order_id):
    return _admin_action(request, order_id, "deliver")


@api_methods("POST")
@api_admin_required
def admin_order_complete(request, order_id):
    return _admin_action(request, order_id, "complete")


@api_methods("POST")
@api_admin_required
def admin_order_cancel(request, order_id):
    return _admin_action(request, order_id, "cancel")


def order_collection(request):
    if request.method == "GET":
        return order_list(request)
    if request.method == "POST":
        return order_create(request)
    return api_error(405, 40501, "请求方法不被允许", headers={"Allow": "GET, POST"})


def admin_order_collection(request):
    if request.method == "GET":
        return admin_order_list(request)
    return api_error(405, 40501, "请求方法不被允许", headers={"Allow": "GET"})
