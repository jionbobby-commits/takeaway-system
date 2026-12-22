from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.dishes.models import Category, Dish, Tag


CATEGORIES = [("主食套餐", 1), ("饮品小食", 2), ("素食轻食", 3)]
TAGS = ["招牌", "素食", "新品"]
# 演示菜单只包含菜名、展示描述和公开价格，不含任何用户或凭据。
DISHES = [
    ("番茄牛腩饭", "24.80", "主食套餐", "番茄慢炖牛腩，配米饭与时蔬。", ["招牌"]),
    ("香煎鸡腿饭", "22.00", "主食套餐", "香煎鸡腿搭配米饭和清爽蔬菜。", ["招牌"]),
    ("时蔬豆腐饭", "16.50", "主食套餐", "时蔬与豆腐，清爽少负担。", ["素食"]),
    ("鲜榨橙汁", "9.90", "饮品小食", "一杯清甜橙汁。", ["新品"]),
    ("南瓜小米粥", "6.00", "素食轻食", "软糯南瓜与小米熬煮的暖胃粥。", ["素食"]),
]


class Command(BaseCommand):
    help = "幂等写入 3 个分类、3 个标签和 5 道演示菜品；不创建用户，不覆盖已有同名数据。"

    @transaction.atomic
    def handle(self, *args, **options):
        categories = {}
        for name, sort_order in CATEGORIES:
            obj, created = Category.objects.get_or_create(name=name, defaults={"sort_order": sort_order})
            categories[name] = obj
            self.stdout.write(("创建" if created else "已存在") + "分类：" + name)
        tags = {}
        for name in TAGS:
            obj, created = Tag.objects.get_or_create(name=name)
            tags[name] = obj
            self.stdout.write(("创建" if created else "已存在") + "标签：" + name)
        for name, price, category_name, description, tag_names in DISHES:
            dish, created = Dish.objects.get_or_create(
                name=name,
                defaults={"price": Decimal(price), "category": categories[category_name], "description": description, "is_available": True},
            )
            if created:
                dish.tags.set([tags[tag_name] for tag_name in tag_names])
            self.stdout.write(("创建" if created else "已存在") + "菜品：" + name)
        self.stdout.write(self.style.SUCCESS("演示菜单已就绪：菜品 %d，分类 %d，标签 %d。" % (Dish.objects.count(), Category.objects.count(), Tag.objects.count())))
