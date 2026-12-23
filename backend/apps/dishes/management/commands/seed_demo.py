from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.dishes.models import Category, Dish, Tag


CATEGORIES = [("主食套餐", 1), ("饮品小食", 2), ("素食轻食", 3)]
TAGS = ["招牌", "素食", "新品"]
# 演示菜单只包含菜名、展示描述和公开价格，不含任何用户或凭据。
# 前 5 道是第一天验收沿用的基础菜单；后续为校园演示菜单扩充。
DISHES = [
    ("番茄牛腩饭", "24.80", "主食套餐", "番茄慢炖牛腩，配米饭与时蔬。", ["招牌"]),
    ("香煎鸡腿饭", "22.00", "主食套餐", "香煎鸡腿搭配米饭和清爽蔬菜。", ["招牌"]),
    ("时蔬豆腐饭", "16.50", "主食套餐", "时蔬与豆腐，清爽少负担。", ["素食"]),
    ("鲜榨橙汁", "9.90", "饮品小食", "一杯清甜橙汁。", ["新品"]),
    ("南瓜小米粥", "6.00", "素食轻食", "软糯南瓜与小米熬煮的暖胃粥。", ["素食"]),
    ("招牌卤肉饭", "23.80", "主食套餐", "慢火卤制的五花肉，配卤蛋与青菜，咸香下饭。", ["招牌"]),
    ("黑椒鸡排饭", "25.80", "主食套餐", "现煎鸡排淋黑椒汁，搭配米饭与玉米时蔬。", ["招牌", "新品"]),
    ("咖喱鸡肉饭", "24.50", "主食套餐", "浓郁咖喱慢炖鸡肉与土豆，拌饭更香。", ["新品"]),
    ("香辣牛肉拌饭", "29.80", "主食套餐", "香辣牛肉配拌饭酱与时蔬，微辣开胃。", ["招牌"]),
    ("金牌猪脚饭", "28.00", "主食套餐", "软糯卤猪脚配酸菜与卤蛋，胶质丰富。", ["招牌"]),
    ("香菇滑鸡饭", "21.80", "主食套餐", "鲜香香菇与嫩滑鸡腿肉同蒸，汤汁拌饭更香。", ["新品"]),
    ("冰鲜柠檬茶", "10.00", "饮品小食", "鲜柠檬现捣，茶香清爽，少糖更解腻。", ["招牌", "新品"]),
    ("生椰拿铁", "14.90", "饮品小食", "椰乳与浓缩咖啡融合，椰香顺滑。", ["新品"]),
    ("蜂蜜柚子茶", "9.50", "饮品小食", "酸甜柚子与蜂蜜交融，温润清爽。", []),
    ("香酥鸡米花", "15.00", "饮品小食", "外酥里嫩的一口鸡米花，配番茄蘸酱。", ["招牌"]),
    ("香甜玉米杯", "8.00", "饮品小食", "粒粒香甜的玉米粒，轻食加餐刚刚好。", ["素食", "新品"]),
    ("蜂蜜黄油薯角", "12.00", "饮品小食", "外脆内绵的薯角裹上蜂蜜黄油，甜咸适口。", ["新品"]),
    ("黑糖珍珠奶茶", "13.00", "饮品小食", "黑糖香浓，珍珠软糯，经典校园人气奶茶。", ["招牌", "新品"]),
    ("田园蔬果沙拉", "18.50", "素食轻食", "多种时蔬配爽口油醋汁，清新又饱腹。", ["素食", "新品"]),
    ("菌菇豆腐汤", "10.80", "素食轻食", "鲜菇嫩豆腐慢煮清汤，暖胃鲜甜。", ["素食", "招牌"]),
]


class Command(BaseCommand):
    help = f"幂等写入 {len(CATEGORIES)} 个分类、{len(TAGS)} 个标签和 {len(DISHES)} 道演示菜品；不创建用户，不覆盖已有同名数据。"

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
