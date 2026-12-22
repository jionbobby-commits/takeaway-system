"""公开只读菜品、分类、标签接口（统一 /api/v1/ 契约）。"""
from datetime import timezone as dt_timezone

from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt

from takeaway_backend.api import api_error, api_methods, ok

from .models import Category, Dish, Tag


def _utc_z(value):
    if timezone.is_naive(value):
        value = timezone.make_aware(value, dt_timezone.utc)
    return value.astimezone(dt_timezone.utc).isoformat().replace("+00:00", "Z")


def dish_to_dict(dish):
    return {
        "id": dish.id,
        "name": dish.name,
        "price": f"{dish.price:.2f}",
        "category_id": dish.category_id,
        "category_name": dish.category.name if dish.category_id else None,
        "description": dish.description,
        "image": dish.image,
        "is_available": dish.is_available,
        "tags": [{"id": tag.id, "name": tag.name} for tag in dish.tags.all()],
        "created_at": _utc_z(dish.created_at),
        "updated_at": _utc_z(dish.updated_at),
    }


def category_to_dict(category):
    return {"id": category.id, "name": category.name, "sort_order": category.sort_order}


def tag_to_dict(tag):
    return {"id": tag.id, "name": tag.name}


def _bad_query(field, message):
    return api_error(400, 40001, "参数校验失败", errors={field: [message]})


def _parse_positive_integer(raw):
    if not raw or not raw.isascii() or not raw.isdigit():
        return None
    try:
        value = int(raw)
    except ValueError:
        return None
    return value if value > 0 else None


def _read_pagination(request):
    raw_page = request.GET.get("page")
    if raw_page is None:
        page = 1
    else:
        page = _parse_positive_integer(raw_page)
        if page is None:
            return None, None, _bad_query("page", "必须是正整数")
    raw_page_size = request.GET.get("page_size")
    if raw_page_size is None:
        page_size = 10
    else:
        page_size = _parse_positive_integer(raw_page_size)
        if page_size is None or page_size > 100:
            return None, None, _bad_query("page_size", "必须是 1 到 100 的整数")
    return page, page_size, None


def _paginate(queryset, page, page_size, serializer):
    total = queryset.count()
    offset = (page - 1) * page_size
    if offset >= total:
        items = []
    else:
        items = [serializer(obj) for obj in queryset[offset : offset + page_size]]
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@api_methods("GET")
@csrf_exempt
def dish_list(request):
    """GET /api/v1/dishes/：分页、筛选、排序；默认包含上架和下架菜品。"""
    page, page_size, error = _read_pagination(request)
    if error:
        return error
    queryset = Dish.objects.select_related("category").prefetch_related("tags").all()
    if "category_id" in request.GET:
        category_id = _parse_positive_integer(request.GET.get("category_id"))
        if category_id is None:
            return _bad_query("category_id", "必须是正整数")
        queryset = queryset.filter(category_id=category_id)
    if "tag_id" in request.GET:
        tag_id = _parse_positive_integer(request.GET.get("tag_id"))
        if tag_id is None:
            return _bad_query("tag_id", "必须是正整数")
        queryset = queryset.filter(tags__id=tag_id).distinct()
    keyword = request.GET.get("keyword")
    if keyword is not None:
        keyword = keyword.strip()
        if keyword:
            queryset = queryset.filter(name__icontains=keyword)
    raw_available = request.GET.get("is_available")
    if raw_available is not None:
        if raw_available == "true":
            queryset = queryset.filter(is_available=True)
        elif raw_available == "false":
            queryset = queryset.filter(is_available=False)
        else:
            return _bad_query("is_available", "只接受 true 或 false")
    sort = request.GET.get("sort", "default")
    orderings = {
        "default": ("-created_at", "-id"),
        "price_asc": ("price", "id"),
        "price_desc": ("-price", "id"),
    }
    if sort not in orderings:
        return _bad_query("sort", "只接受 default、price_asc 或 price_desc")
    queryset = queryset.order_by(*orderings[sort])
    return ok(_paginate(queryset, page, page_size, dish_to_dict))


@api_methods("GET")
@csrf_exempt
def dish_detail(request, dish_id):
    try:
        dish = Dish.objects.select_related("category").prefetch_related("tags").get(pk=dish_id)
    except Dish.DoesNotExist:
        return api_error(404, 40401, "菜品不存在", errors={"id": ["未找到"]})
    return ok(dish_to_dict(dish))


@api_methods("GET")
@csrf_exempt
def category_list(request):
    """GET /api/v1/categories/：按 sort_order、id 升序分页。"""
    page, page_size, error = _read_pagination(request)
    if error:
        return error
    queryset = Category.objects.order_by("sort_order", "id")
    return ok(_paginate(queryset, page, page_size, category_to_dict))


@api_methods("GET")
@csrf_exempt
def tag_list(request):
    """GET /api/v1/tags/：按 id 升序分页，返回标签 id 与名称。"""
    page, page_size, error = _read_pagination(request)
    if error:
        return error
    queryset = Tag.objects.order_by("id")
    return ok(_paginate(queryset, page, page_size, tag_to_dict))
