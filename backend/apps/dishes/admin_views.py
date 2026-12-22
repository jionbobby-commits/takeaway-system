"""管理员菜品 / 分类写接口：Session 登录 + staff 权限 + CSRF，全部返回统一 JSON。"""
import json
from decimal import Decimal, InvalidOperation

from django.db import IntegrityError
from django.views.decorators.csrf import csrf_exempt

from takeaway_backend.api import api_admin_required, api_error, api_methods, ok

from .models import Category, Dish
from .views import (
    category_list as public_category_list,
    category_to_dict,
    dish_list as public_dish_list,
    dish_to_dict,
)

DISH_FIELDS = {
    "name",
    "price",
    "category_id",
    "description",
    "image",
    "is_available",
}
CATEGORY_FIELDS = {"name", "sort_order"}
MAX_PRICE = Decimal("1000000.00")


def _read_json_object(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, api_error(400, 40001, "请求体不是有效的 JSON")
    if not isinstance(payload, dict):
        return None, api_error(400, 40001, "请求体必须是 JSON 对象")
    return payload, None


def _unknown_fields(payload, allowed, errors):
    for field in sorted(set(payload) - allowed):
        errors[field] = ["不支持该字段"]


def _name_value(raw, label, max_length):
    if not isinstance(raw, str):
        return None, f"{label}必须是字符串"
    cleaned = raw.strip()
    if not cleaned:
        return None, f"{label}不能为空"
    if len(cleaned) > max_length:
        return None, f"{label}不能超过 {max_length} 个字符"
    return cleaned, None


def _price_value(raw):
    if isinstance(raw, bool) or not isinstance(raw, (str, int, float)):
        return None, "价格必须是数字或数字字符串"
    if isinstance(raw, str):
        raw = raw.strip()
        if not raw:
            return None, "价格必须是数字或数字字符串"
    try:
        value = Decimal(str(raw))
    except (InvalidOperation, ValueError):
        return None, "价格必须是合法数字"
    if not value.is_finite():
        return None, "价格必须是有限数字"
    if value < 0:
        return None, "价格不能为负数"
    if value >= MAX_PRICE:
        return None, "价格必须小于 1000000.00"
    try:
        normalized = value.quantize(Decimal("0.01"))
    except InvalidOperation:
        return None, "价格最多保留两位小数"
    if normalized != value:
        return None, "价格最多保留两位小数"
    return normalized, None


def _validate_dish(payload, partial=False):
    errors = {}
    cleaned = {}
    _unknown_fields(payload, DISH_FIELDS, errors)

    if not partial:
        for required in ("name", "price"):
            if required not in payload:
                errors[required] = ["该字段必填"]

    if "name" in payload:
        value, message = _name_value(payload["name"], "菜品名称", 100)
        if message:
            errors["name"] = [message]
        else:
            cleaned["name"] = value

    if "price" in payload:
        value, message = _price_value(payload["price"])
        if message:
            errors["price"] = [message]
        else:
            cleaned["price"] = value

    if "category_id" in payload:
        value = payload["category_id"]
        if value is None:
            cleaned["category_id"] = None
        elif type(value) is not int or value <= 0:
            errors["category_id"] = ["category_id 必须是正整数或 null"]
        elif not Category.objects.filter(pk=value).exists():
            errors["category_id"] = ["指定的分类不存在"]
        else:
            cleaned["category_id"] = value

    if "description" in payload:
        value = payload["description"]
        if not isinstance(value, str):
            errors["description"] = ["菜品描述必须是字符串"]
        elif len(value.strip()) > 2000:
            errors["description"] = ["菜品描述不能超过 2000 个字符"]
        else:
            cleaned["description"] = value.strip()

    if "image" in payload:
        value = payload["image"]
        if not isinstance(value, str):
            errors["image"] = ["图片地址必须是字符串"]
        elif len(value.strip()) > 255:
            errors["image"] = ["图片地址不能超过 255 个字符"]
        else:
            cleaned["image"] = value.strip()

    if "is_available" in payload:
        value = payload["is_available"]
        if type(value) is not bool:
            errors["is_available"] = ["is_available 必须是布尔值"]
        else:
            cleaned["is_available"] = value

    if partial and not payload:
        errors["body"] = ["至少提供一个要修改的字段"]

    if errors:
        return None, errors
    if not partial:
        cleaned.setdefault("category_id", None)
        cleaned.setdefault("description", "")
        cleaned.setdefault("image", "")
        cleaned.setdefault("is_available", True)
    return cleaned, None


def _validate_category(payload, partial=False):
    errors = {}
    cleaned = {}
    _unknown_fields(payload, CATEGORY_FIELDS, errors)

    if not partial and "name" not in payload:
        errors["name"] = ["该字段必填"]
    if "name" in payload:
        value, message = _name_value(payload["name"], "分类名称", 50)
        if message:
            errors["name"] = [message]
        else:
            cleaned["name"] = value

    if "sort_order" in payload:
        value = payload["sort_order"]
        if type(value) is not int or not 0 <= value <= 1000000:
            errors["sort_order"] = ["sort_order 必须是 0 到 1000000 的整数"]
        else:
            cleaned["sort_order"] = value

    if partial and not payload:
        errors["body"] = ["至少提供一个要修改的字段"]

    if errors:
        return None, errors
    if not partial:
        cleaned.setdefault("sort_order", 0)
    return cleaned, None


def _dish_not_found():
    return api_error(404, 40401, "菜品不存在", errors={"id": ["未找到"]})


def _category_not_found():
    return api_error(404, 40402, "分类不存在", errors={"id": ["未找到"]})


@api_methods("GET")
@api_admin_required
@csrf_exempt
def admin_dish_list(request):
    return public_dish_list(request)


@api_methods("POST")
@api_admin_required
def admin_dish_create(request):
    payload, error_response = _read_json_object(request)
    if error_response is not None:
        return error_response
    cleaned, errors = _validate_dish(payload)
    if errors:
        return api_error(400, 40001, "参数校验失败", errors=errors)
    dish = Dish.objects.create(**cleaned)
    dish = Dish.objects.select_related("category").get(pk=dish.pk)
    return ok(dish_to_dict(dish), message="菜品创建成功", status=201)


@api_methods("GET", "PATCH", "DELETE")
@api_admin_required
def admin_dish_detail(request, dish_id):
    try:
        dish = Dish.objects.select_related("category").get(pk=dish_id)
    except Dish.DoesNotExist:
        return _dish_not_found()

    if request.method == "GET":
        return ok(dish_to_dict(dish))
    if request.method == "DELETE":
        deleted_id = dish.pk
        dish.delete()
        return ok({"id": deleted_id}, message="菜品删除成功")

    payload, error_response = _read_json_object(request)
    if error_response is not None:
        return error_response
    cleaned, errors = _validate_dish(payload, partial=True)
    if errors:
        return api_error(400, 40001, "参数校验失败", errors=errors)
    for field, value in cleaned.items():
        setattr(dish, field, value)
    dish.save(update_fields=list(cleaned) + ["updated_at"])
    dish = Dish.objects.select_related("category").get(pk=dish.pk)
    return ok(dish_to_dict(dish), message="菜品更新成功")


@api_methods("GET")
@api_admin_required
@csrf_exempt
def admin_category_list(request):
    return public_category_list(request)


@api_methods("POST")
@api_admin_required
def admin_category_create(request):
    payload, error_response = _read_json_object(request)
    if error_response is not None:
        return error_response
    cleaned, errors = _validate_category(payload)
    if errors:
        return api_error(400, 40001, "参数校验失败", errors=errors)
    if Category.objects.filter(name__iexact=cleaned["name"]).exists():
        return api_error(409, 40902, "分类名称已存在", errors={"name": ["该分类名称已被使用"]})
    try:
        category = Category.objects.create(**cleaned)
    except IntegrityError:
        return api_error(409, 40902, "分类名称已存在", errors={"name": ["该分类名称已被使用"]})
    return ok(category_to_dict(category), message="分类创建成功", status=201)


@api_methods("GET", "PATCH", "DELETE")
@api_admin_required
def admin_category_detail(request, category_id):
    try:
        category = Category.objects.get(pk=category_id)
    except Category.DoesNotExist:
        return _category_not_found()

    if request.method == "GET":
        return ok(category_to_dict(category))
    if request.method == "DELETE":
        deleted_id = category.pk
        category.delete()
        return ok({"id": deleted_id}, message="分类删除成功")

    payload, error_response = _read_json_object(request)
    if error_response is not None:
        return error_response
    cleaned, errors = _validate_category(payload, partial=True)
    if errors:
        return api_error(400, 40001, "参数校验失败", errors=errors)
    if "name" in cleaned and Category.objects.filter(
        name__iexact=cleaned["name"]
    ).exclude(pk=category.pk).exists():
        return api_error(409, 40902, "分类名称已存在", errors={"name": ["该分类名称已被使用"]})
    for field, value in cleaned.items():
        setattr(category, field, value)
    try:
        category.save(update_fields=list(cleaned))
    except IntegrityError:
        return api_error(409, 40902, "分类名称已存在", errors={"name": ["该分类名称已被使用"]})
    return ok(category_to_dict(category), message="分类更新成功")
