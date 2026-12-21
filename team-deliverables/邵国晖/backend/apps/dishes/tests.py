from django.test import TestCase
from django.urls import reverse

from .models import Category, Dish


class DishAPITestCase(TestCase):
    """菜品查询 API 的单元测试。"""

    def setUp(self):
        # 准备测试数据
        self.cat_hot = Category.objects.create(name='热菜', sort_order=1)
        self.cat_drink = Category.objects.create(name='饮料', sort_order=2)
        self.dish1 = Dish.objects.create(
            name='宫保鸡丁', price='28.00', category=self.cat_hot,
            description='经典川菜', is_available=True,
        )
        self.dish2 = Dish.objects.create(
            name='可乐', price='5.00', category=self.cat_drink,
            description='冰镇饮料', is_available=True,
        )
        self.dish3 = Dish.objects.create(
            name='酸辣汤', price='15.00', category=self.cat_hot,
            is_available=False,  # 已下架
        )

    def test_dish_list_returns_all(self):
        """列表接口默认返回全部菜品。"""
        resp = self.client.get(reverse('dish_list'))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()['data']
        self.assertEqual(len(data), 3)

    def test_dish_list_filter_by_category(self):
        """按分类筛选。"""
        resp = self.client.get(reverse('dish_list'), {'category_id': self.cat_hot.id})
        data = resp.json()['data']
        self.assertEqual(len(data), 2)  # 热菜有 2 道（含已下架的酸辣汤）

    def test_dish_list_filter_available(self):
        """只查在售菜品。"""
        resp = self.client.get(reverse('dish_list'), {'available': '1'})
        data = resp.json()['data']
        self.assertEqual(len(data), 2)  # 只有宫保鸡丁和可乐在售

    def test_dish_list_keyword_search(self):
        """按菜名模糊搜索。"""
        resp = self.client.get(reverse('dish_list'), {'keyword': '鸡'})
        data = resp.json()['data']
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['name'], '宫保鸡丁')

    def test_dish_detail_ok(self):
        """详情接口正常返回。"""
        resp = self.client.get(reverse('dish_detail', args=[self.dish1.id]))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()['data']
        self.assertEqual(data['name'], '宫保鸡丁')
        self.assertEqual(data['price'], '28.00')

    def test_dish_detail_not_found(self):
        """详情接口：菜品不存在返回 404。"""
        resp = self.client.get(reverse('dish_detail', args=[9999]))
        self.assertEqual(resp.status_code, 404)
