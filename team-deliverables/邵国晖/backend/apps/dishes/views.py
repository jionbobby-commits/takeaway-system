import json

from django.http import JsonResponse
from django.views.decorators.http import require_GET

from .models import Category, Dish


def _dish_to_dict(dish):
    """把一个 Dish 对象转成前端需要的字典（JSON 格式）。"""
    return {
        'id': dish.id,
        'name': dish.name,
        'price': str(dish.price),  # Decimal 转字符串，避免 JSON 序列化报错
        'category': dish.category.name if dish.category else None,
        'category_id': dish.category_id,
        'description': dish.description,
        'image': dish.image,
        'is_available': dish.is_available,
        'created_at': dish.created_at.isoformat(),
    }


@require_GET
def dish_list(request):
    """
    菜品列表接口：
    GET /api/dishes/
    可选查询参数：
      - category_id：按分类 ID 筛选
      - keyword：按菜名模糊搜索
      - available：传 1 只返回在售，传 0 只返回下架；不传返回全部
    """
    queryset = Dish.objects.select_related('category').all()

    # 按分类筛选
    category_id = request.GET.get('category_id')
    if category_id:
        try:
            queryset = queryset.filter(category_id=int(category_id))
        except (ValueError, TypeError):
            return JsonResponse({'code': 400, 'message': 'category_id 必须是整数'}, status=400)

    # 按菜名模糊搜索
    keyword = request.GET.get('keyword')
    if keyword:
        queryset = queryset.filter(name__icontains=keyword)

    # 按是否在售筛选
    available = request.GET.get('available')
    if available == '1':
        queryset = queryset.filter(is_available=True)
    elif available == '0':
        queryset = queryset.filter(is_available=False)

    data = [_dish_to_dict(d) for d in queryset]
    return JsonResponse({'code': 0, 'message': 'ok', 'data': data})


@require_GET
def dish_detail(request, dish_id):
    """
    菜品详情接口：
    GET /api/dishes/<id>/
    """
    try:
        dish = Dish.objects.select_related('category').get(pk=dish_id)
    except Dish.DoesNotExist:
        return JsonResponse({'code': 404, 'message': '菜品不存在'}, status=404)

    return JsonResponse({'code': 0, 'message': 'ok', 'data': _dish_to_dict(dish)})


@require_GET
def category_list(request):
    """分类列表接口：GET /api/categories/"""
    categories = Category.objects.all()
    data = [
        {'id': c.id, 'name': c.name, 'sort_order': c.sort_order}
        for c in categories
    ]
    return JsonResponse({'code': 0, 'message': 'ok', 'data': data})
