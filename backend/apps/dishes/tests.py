import json
from datetime import datetime
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .models import Category, Dish

User = get_user_model()
PASSWORD = "StaffPass!2026"


class DishPublicAPITestCase(TestCase):
    """祁宁原 6 个查询意图全部保留，并按主工程统一契约校验。"""

    def setUp(self):
        self.cat_hot = Category.objects.create(name="热菜", sort_order=1)
        self.cat_drink = Category.objects.create(name="饮料", sort_order=2)
        self.dish1 = Dish.objects.create(
            name="宫保鸡丁",
            price="28.00",
            category=self.cat_hot,
            description="经典川菜",
            is_available=True,
        )
        self.dish2 = Dish.objects.create(
            name="可乐", price="5.00", category=self.cat_drink, description="冰镇饮料", is_available=True
        )
        self.dish3 = Dish.objects.create(name="酸辣汤", price="15.00", category=self.cat_hot, is_available=False)

    def test_dish_list_returns_all_default_including_unavailable(self):
        response = self.client.get(reverse("dish_list"))
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(set(body), {"code", "message", "data"})
        self.assertEqual(body["code"], 0)
        self.assertEqual(body["data"]["total"], 3)
        self.assertEqual(body["data"]["page"], 1)
        self.assertEqual(body["data"]["page_size"], 10)
        self.assertCountEqual(
            [item["name"] for item in body["data"]["items"]], ["宫保鸡丁", "可乐", "酸辣汤"]
        )

    def test_dish_list_filter_by_category_includes_unavailable(self):
        response = self.client.get(reverse("dish_list"), {"category_id": self.cat_hot.id})
        data = response.json()["data"]
        self.assertEqual(data["total"], 2)
        self.assertCountEqual([item["name"] for item in data["items"]], ["宫保鸡丁", "酸辣汤"])

    def test_dish_list_filter_available_and_combined(self):
        response = self.client.get(reverse("dish_list"), {"is_available": "true"})
        self.assertEqual(response.json()["data"]["total"], 2)
        response = self.client.get(reverse("dish_list"), {"is_available": "false"})
        self.assertEqual([item["name"] for item in response.json()["data"]["items"]], ["酸辣汤"])
        combined = self.client.get(
            reverse("dish_list"), {"category_id": self.cat_hot.id, "is_available": "true"}
        )
        self.assertEqual([item["name"] for item in combined.json()["data"]["items"]], ["宫保鸡丁"])

    def test_dish_list_keyword_search_is_trimmed_icontains(self):
        response = self.client.get(reverse("dish_list"), {"keyword": "  鸡  "})
        data = response.json()["data"]
        self.assertEqual(data["total"], 1)
        self.assertEqual(data["items"][0]["name"], "宫保鸡丁")
        blank = self.client.get(reverse("dish_list"), {"keyword": "   "})
        self.assertEqual(blank.json()["data"]["total"], 3)

    def test_dish_detail_returns_unified_fields_and_price_string(self):
        response = self.client.get(reverse("dish_detail", args=[self.dish1.id]))
        self.assertEqual(response.status_code, 200)
        item = response.json()["data"]
        self.assertEqual(item["name"], "宫保鸡丁")
        self.assertEqual(item["price"], "28.00")
        self.assertIsInstance(item["price"], str)
        self.assertEqual(item["category_id"], self.cat_hot.id)
        self.assertEqual(item["category_name"], "热菜")
        self.assertEqual(item["description"], "经典川菜")
        self.assertIs(item["is_available"], True)
        self.assertEqual(item["tags"], [])
        self.assertEqual(
            set(item),
            {
                "id",
                "name",
                "price",
                "category_id",
                "category_name",
                "description",
                "image",
                "is_available",
                "tags",
                "created_at",
                "updated_at",
            },
        )
        for field in ("created_at", "updated_at"):
            self.assertTrue(item[field].endswith("Z"))
            parsed = datetime.fromisoformat(item[field].replace("Z", "+00:00"))
            self.assertIsNotNone(parsed.tzinfo)
            self.assertEqual(parsed.utcoffset().total_seconds(), 0)

    def test_dish_detail_not_found_is_unified_json_404(self):
        response = self.client.get(reverse("dish_detail", args=[9999]))
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(response.json()["code"], 40401)
        self.assertNotIn("items", response.json())

    def test_dish_list_sort_price_ascending_and_descending(self):
        asc = self.client.get(reverse("dish_list"), {"sort": "price_asc"}).json()["data"]["items"]
        self.assertEqual([item["price"] for item in asc], ["5.00", "15.00", "28.00"])
        desc = self.client.get(reverse("dish_list"), {"sort": "price_desc"}).json()["data"]["items"]
        self.assertEqual([item["price"] for item in desc], ["28.00", "15.00", "5.00"])

    def test_dish_list_pagination_without_duplicate_or_loss(self):
        response = self.client.get(reverse("dish_list"), {"page": 1, "page_size": 2})
        first = response.json()["data"]
        self.assertEqual((first["total"], first["page"], first["page_size"], len(first["items"])), (3, 1, 2, 2))
        response = self.client.get(reverse("dish_list"), {"page": 2, "page_size": 2})
        second = response.json()["data"]
        self.assertEqual((second["total"], second["page"], len(second["items"])), (3, 2, 1))
        ids = [item["id"] for item in first["items"] + second["items"]]
        self.assertEqual(len(set(ids)), 3)
        beyond = self.client.get(reverse("dish_list"), {"page": 3, "page_size": 2}).json()["data"]
        self.assertEqual(beyond["items"], [])
        self.assertEqual(beyond["total"], 3)

    def test_dish_list_invalid_query_parameters_are_json_400(self):
        invalid = [
            ({"page": "0"}, "page"),
            ({"page": "abc"}, "page"),
            ({"page": "1.5"}, "page"),
            ({"page_size": "0"}, "page_size"),
            ({"page_size": "101"}, "page_size"),
            ({"category_id": "abc"}, "category_id"),
            ({"category_id": "0"}, "category_id"),
            ({"is_available": "1"}, "is_available"),
            ({"is_available": "TRUE"}, "is_available"),
            ({"sort": "cheap"}, "sort"),
        ]
        for params, field in invalid:
            with self.subTest(params=params):
                response = self.client.get(reverse("dish_list"), params)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["code"], 40001)
                self.assertIn(field, response.json()["errors"])

    def test_category_list_is_paginated_and_sorted_by_sort_order_then_id(self):
        response = self.client.get(reverse("categories"))
        data = response.json()["data"]
        self.assertEqual(data["total"], 2)
        self.assertEqual([item["name"] for item in data["items"]], ["热菜", "饮料"])
        self.assertEqual(data["items"][0], {"id": self.cat_hot.id, "name": "热菜", "sort_order": 1})
        page2 = self.client.get(reverse("categories"), {"page": 2, "page_size": 1}).json()["data"]
        self.assertEqual([item["name"] for item in page2["items"]], ["饮料"])
        bad = self.client.get(reverse("categories"), {"page": "0"})
        self.assertEqual(bad.status_code, 400)
        self.assertEqual(bad.json()["code"], 40001)

    def test_public_method_guards_are_json_405_without_csrf_bypass(self):
        for method in ("post", "put", "patch", "delete"):
            with self.subTest(method=method):
                response = getattr(self.client, method)(reverse("dish_list"))
                self.assertEqual(response.status_code, 405)
                self.assertEqual(response.json()["code"], 40501)
                self.assertEqual(response["Allow"], "GET")
        detail = self.client.post(reverse("dish_detail", args=[self.dish1.id]))
        self.assertEqual(detail.status_code, 405)
        self.assertEqual(detail.json()["code"], 40501)


class AdminMenuAPITestCase(TestCase):
    """管理员菜品/分类：角色边界、CSRF、CRUD、输入校验和数据库副作用。"""

    @classmethod
    def setUpTestData(cls):
        cls.normal = User.objects.create_user(username="normal", password=PASSWORD)
        cls.staff = User.objects.create_user(username="staff", password=PASSWORD, is_staff=True)
        cls.superuser = User.objects.create_user(
            username="super", password=PASSWORD, is_superuser=True
        )
        cls.inactive_staff = User.objects.create_user(
            username="inactive", password=PASSWORD, is_staff=True, is_active=False
        )
        cls.cat_hot = Category.objects.create(name="热菜", sort_order=1)
        cls.cat_drink = Category.objects.create(name="饮料", sort_order=2)
        cls.dish1 = Dish.objects.create(
            name="宫保鸡丁", price="28.00", category=cls.cat_hot, description="经典川菜"
        )
        cls.dish2 = Dish.objects.create(
            name="酸梅汤", price="6.50", category=cls.cat_drink, is_available=False
        )

    def staff_client(self, user=None):
        client = Client(enforce_csrf_checks=True)
        initial = client.get(reverse("auth_csrf")).json()["data"]["csrf_token"]
        login = client.post(
            reverse("auth_login"),
            data=json.dumps({"username": (user or self.staff).username, "password": PASSWORD}),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=initial,
        )
        self.assertEqual(login.status_code, 200)
        return client

    def write(self, client, method, url, payload=None):
        kwargs = {"HTTP_X_CSRFTOKEN": client.cookies["csrftoken"].value}
        if payload is not None:
            kwargs["data"] = json.dumps(payload)
            kwargs["content_type"] = "application/json"
        return getattr(client, method)(url, **kwargs)

    def test_anonymous_get_admin_endpoints_is_401(self):
        urls = [
            reverse("admin_dish_list"),
            reverse("admin_dish_detail", args=[self.dish1.id]),
            reverse("admin_category_list"),
            reverse("admin_category_detail", args=[self.cat_hot.id]),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 401)
                self.assertEqual(response.json()["code"], 40100)

    def test_anonymous_write_with_valid_csrf_is_401_not_csrf_error(self):
        client = Client(enforce_csrf_checks=True)
        token = client.get(reverse("auth_csrf")).json()["data"]["csrf_token"]
        response = client.post(
            reverse("admin_category_list"),
            data=json.dumps({"name": "主食"}),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["code"], 40100)
        self.assertFalse(Category.objects.filter(name="主食").exists())

    def test_staff_and_superuser_allowed_normal_and_inactive_denied(self):
        for user, expected in [(self.staff, 200), (self.superuser, 200)]:
            with self.subTest(user=user.username):
                client = Client()
                client.force_login(user)
                response = client.get(reverse("admin_dish_list"))
                self.assertEqual(response.status_code, expected)
                self.assertEqual(response.json()["data"]["total"], 2)
        for user, expected_status, expected_code in [
            (self.normal, 403, 40300),
            (self.inactive_staff, 401, 40100),
        ]:
            with self.subTest(user=user.username):
                client = Client()
                client.force_login(user)
                current = client.get(reverse("admin_dish_list"))
                self.assertEqual(current.status_code, expected_status)
                self.assertEqual(current.json()["code"], expected_code)

    def test_normal_user_denied_all_admin_operations_even_with_csrf(self):
        client = self.staff_client(self.normal)
        operations = [
            ("get", reverse("admin_dish_list"), None),
            ("get", reverse("admin_dish_detail", args=[self.dish1.id]), None),
            ("post", reverse("admin_dish_list"), {"name": "越权菜", "price": "1.00"}),
            ("patch", reverse("admin_dish_detail", args=[self.dish1.id]), {"name": "越权改名"}),
            ("delete", reverse("admin_dish_detail", args=[self.dish1.id]), None),
            ("get", reverse("admin_category_list"), None),
            ("get", reverse("admin_category_detail", args=[self.cat_hot.id]), None),
            ("post", reverse("admin_category_list"), {"name": "越权分类"}),
            ("patch", reverse("admin_category_detail", args=[self.cat_hot.id]), {"name": "越权改名"}),
            ("delete", reverse("admin_category_detail", args=[self.cat_hot.id]), None),
        ]
        for method, url, payload in operations:
            with self.subTest(method=method, url=url):
                response = self.write(client, method, url, payload)
                self.assertEqual(response.status_code, 403)
                self.assertEqual(response.json()["code"], 40300)
        self.dish1.refresh_from_db()
        self.cat_hot.refresh_from_db()
        self.assertEqual(self.dish1.name, "宫保鸡丁")
        self.assertEqual(self.cat_hot.name, "热菜")

    def test_admin_writes_require_csrf(self):
        client = self.staff_client()
        for method, url, payload in [
            ("post", reverse("admin_category_list"), {"name": "未授权写入"}),
            ("post", reverse("admin_dish_list"), {"name": "未授权写入", "price": "1.00"}),
            ("patch", reverse("admin_dish_detail", args=[self.dish1.id]), {"name": "未授权写入"}),
            ("delete", reverse("admin_dish_detail", args=[self.dish1.id]), None),
        ]:
            with self.subTest(method=method, url=url):
                kwargs = {}
                if payload is not None:
                    kwargs = {"data": json.dumps(payload), "content_type": "application/json"}
                response = getattr(client, method)(url, **kwargs)
                self.assertEqual(response.status_code, 403)
                self.assertEqual(response.json()["code"], 40301)
        self.assertTrue(Category.objects.filter(pk=self.cat_hot.id).exists())
        self.assertTrue(Dish.objects.filter(pk=self.dish1.id).exists())

    def test_admin_list_uses_same_pagination_filters(self):
        client = self.staff_client()
        response = client.get(
            reverse("admin_dish_list"),
            {"category_id": self.cat_drink.id, "is_available": "false", "page_size": 1},
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()["data"]
        self.assertEqual((data["total"], len(data["items"]), data["items"][0]["name"]), (1, 1, "酸梅汤"))
        self.assertEqual(client.get(reverse("admin_category_list")).json()["data"]["total"], 2)

    def test_category_crud_trim_defaults_and_unique_rules(self):
        client = self.staff_client()
        created = self.write(client, "post", reverse("admin_category_list"), {"name": "  主食  ", "sort_order": 3})
        self.assertEqual(created.status_code, 201)
        body = created.json()
        self.assertEqual(body["code"], 0)
        item = body["data"]
        self.assertEqual((item["name"], item["sort_order"]), ("主食", 3))
        self.assertTrue(Category.objects.filter(pk=item["id"], name="主食").exists())

        defaults = self.write(client, "post", reverse("admin_category_list"), {"name": "默认排序"})
        self.assertEqual(defaults.status_code, 201)
        self.assertEqual(defaults.json()["data"]["sort_order"], 0)

        renamed = self.write(
            client, "patch", reverse("admin_category_detail", args=[item["id"]]), {"name": " 主食精选 ", "sort_order": 9}
        )
        self.assertEqual(renamed.status_code, 200)
        self.assertEqual((renamed.json()["data"]["name"], renamed.json()["data"]["sort_order"]), ("主食精选", 9))

        duplicate = self.write(client, "post", reverse("admin_category_list"), {"name": "饮料"})
        self.assertEqual(duplicate.status_code, 409)
        self.assertEqual(duplicate.json()["code"], 40902)
        self.assertEqual(Category.objects.filter(name="饮料").count(), 1)

        drinks = self.write(client, "post", reverse("admin_category_list"), {"name": "Drinks"})
        self.assertEqual(drinks.status_code, 201)
        case_duplicate = self.write(client, "post", reverse("admin_category_list"), {"name": "drinks"})
        self.assertEqual(case_duplicate.status_code, 409)
        self.assertEqual(case_duplicate.json()["code"], 40902)
        also_duplicate_patch = self.write(
            client, "patch", reverse("admin_category_detail", args=[drinks.json()["data"]["id"]]), {"name": "默认排序"}
        )
        self.assertEqual(also_duplicate_patch.status_code, 409)

        deleted = self.write(client, "delete", reverse("admin_category_detail", args=[item["id"]]))
        self.assertEqual(deleted.status_code, 200)
        self.assertEqual(deleted.json()["data"], {"id": item["id"]})
        self.assertFalse(Category.objects.filter(pk=item["id"]).exists())
        missing = self.write(client, "get", reverse("admin_category_detail", args=[item["id"]]))
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.json()["code"], 40402)

    def test_dish_crud_keeps_defaults_validates_types_and_returns_canonical_data(self):
        client = self.staff_client()
        payload = {
            "name": "  新品盖饭  ",
            "price": "12.5",
            "category_id": self.cat_hot.id,
            "description": "  当日现做  ",
            "image": " /media/new.png ",
            "is_available": False,
        }
        created = self.write(client, "post", reverse("admin_dish_list"), payload)
        self.assertEqual(created.status_code, 201)
        item = created.json()["data"]
        new_id = item["id"]
        self.assertEqual(item["name"], "新品盖饭")
        self.assertEqual(item["price"], "12.50")
        self.assertEqual(item["category_name"], "热菜")
        self.assertEqual(item["description"], "当日现做")
        self.assertEqual(item["image"], "/media/new.png")
        self.assertIs(item["is_available"], False)
        dish = Dish.objects.get(pk=new_id)
        self.assertEqual(dish.price, Decimal("12.50"))
        self.assertEqual(dish.category_id, self.cat_hot.id)

        fetched = self.write(client, "get", reverse("admin_dish_detail", args=[new_id]))
        self.assertEqual(fetched.status_code, 200)
        self.assertEqual(fetched.json()["data"], item)

        patched = self.write(
            client,
            "patch",
            reverse("admin_dish_detail", args=[new_id]),
            {"name": "升级盖饭", "price": 19.9, "category_id": self.cat_drink.id, "is_available": True},
        )
        self.assertEqual(patched.status_code, 200)
        updated = patched.json()["data"]
        self.assertEqual(updated["name"], "升级盖饭")
        self.assertEqual(updated["price"], "19.90")
        self.assertIsInstance(updated["price"], str)
        self.assertEqual(updated["category_id"], self.cat_drink.id)
        self.assertEqual(updated["category_name"], "饮料")
        self.assertIs(updated["is_available"], True)
        self.assertEqual(updated["description"], "当日现做")
        self.assertEqual(updated["image"], "/media/new.png")
        self.assertGreaterEqual(updated["updated_at"], updated["created_at"])

        null_category = self.write(
            client, "patch", reverse("admin_dish_detail", args=[new_id]), {"category_id": None}
        )
        self.assertEqual(null_category.status_code, 200)
        self.assertIsNone(null_category.json()["data"]["category_id"])
        self.assertIsNone(null_category.json()["data"]["category_name"])

        minimal = self.write(client, "post", reverse("admin_dish_list"), {"name": "赠品", "price": 0})
        self.assertEqual(minimal.status_code, 201)
        self.assertEqual(minimal.json()["data"]["price"], "0.00")
        self.assertIsNone(minimal.json()["data"]["category_id"])
        self.assertEqual(minimal.json()["data"]["description"], "")
        self.assertEqual(minimal.json()["data"]["image"], "")
        self.assertIs(minimal.json()["data"]["is_available"], True)

        deleted = self.write(client, "delete", reverse("admin_dish_detail", args=[new_id]))
        self.assertEqual(deleted.status_code, 200)
        self.assertEqual(deleted.json()["data"], {"id": new_id})
        self.assertFalse(Dish.objects.filter(pk=new_id).exists())
        gone = client.get(reverse("admin_dish_detail", args=[new_id]))
        self.assertEqual(gone.status_code, 404)
        self.assertEqual(gone.json()["code"], 40401)

    def test_deleting_category_keeps_dishes_and_sets_category_null(self):
        client = self.staff_client()
        response = self.write(client, "delete", reverse("admin_category_detail", args=[self.cat_drink.id]))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Category.objects.filter(pk=self.cat_drink.id).exists())
        survived = Dish.objects.get(pk=self.dish2.id)
        self.assertEqual(survived.name, "酸梅汤")
        self.assertIsNone(survived.category_id)
        detail = client.get(reverse("dish_detail", args=[self.dish2.id])).json()["data"]
        self.assertIsNone(detail["category_id"])
        self.assertIsNone(detail["category_name"])
        self.assertEqual(detail["description"], "")
        self.assertIs(detail["is_available"], False)

    def test_dish_create_invalid_fields_return_field_errors_and_do_not_write(self):
        client = self.staff_client()
        before = Dish.objects.count()
        valid = {"name": "测试菜", "price": "10.00"}
        cases = [
            ("missing name", {"price": "10.00"}, "name"),
            ("missing price", {"name": "测试菜"}, "price"),
            ("blank name", dict(valid, name="   "), "name"),
            ("non-string name", dict(valid, name=7), "name"),
            ("too long name", dict(valid, name="菜" * 101), "name"),
            ("empty price", dict(valid, price=" "), "price"),
            ("NaN-like string", dict(valid, price="NaN"), "price"),
            ("infinite number", dict(valid, price="Infinity"), "price"),
            ("negative price", dict(valid, price="-0.01"), "price"),
            ("three decimals", dict(valid, price="12.345"), "price"),
            ("too large price", dict(valid, price="1000000.00"), "price"),
            ("boolean price", dict(valid, price=True), "price"),
            ("wrong category type", dict(valid, category_id=str(self.cat_hot.id)), "category_id"),
            ("missing category", dict(valid, category_id=999999), "category_id"),
            ("wrong description type", dict(valid, description=123), "description"),
            ("description too long", dict(valid, description="字" * 2001), "description"),
            ("wrong image type", dict(valid, image=[]), "image"),
            ("image too long", dict(valid, image="a" * 256), "image"),
            ("string boolean", dict(valid, is_available="false"), "is_available"),
            ("unknown field", dict(valid, is_recommended=True), "is_recommended"),
        ]
        for label, payload, field in cases:
            with self.subTest(case=label):
                response = self.write(client, "post", reverse("admin_dish_list"), payload)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["code"], 40001)
                self.assertIn(field, response.json()["errors"])
        self.assertEqual(Dish.objects.count(), before)

    def test_dish_patch_rejects_empty_unknown_and_invalid_without_partial_update(self):
        client = self.staff_client()
        url = reverse("admin_dish_detail", args=[self.dish1.id])
        for payload, field in [
            ({}, "body"),
            ({"unknown": "x"}, "unknown"),
            ({"name": "  "}, "name"),
            ({"price": "12.345"}, "price"),
            ({"price": -1}, "price"),
            ({"category_id": 999999}, "category_id"),
            ({"is_available": "yes"}, "is_available"),
            ({"name": "合法新名字", "price": "-1"}, "price"),
        ]:
            with self.subTest(payload=payload):
                response = self.write(client, "patch", url, payload)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["code"], 40001)
                self.assertIn(field, response.json()["errors"])
        self.dish1.refresh_from_db()
        self.assertEqual(self.dish1.name, "宫保鸡丁")
        self.assertEqual(self.dish1.price, Decimal("28.00"))

    def test_category_invalid_fields_without_writes(self):
        client = self.staff_client()
        before = Category.objects.count()
        for payload, field in [
            ({}, "name"),
            ({"name": "   "}, "name"),
            ({"name": "类" * 51}, "name"),
            ({"name": 1}, "name"),
            ({"name": "合法分类", "sort_order": -1}, "sort_order"),
            ({"name": "合法分类", "sort_order": 1000001}, "sort_order"),
            ({"name": "合法分类", "sort_order": "1"}, "sort_order"),
            ({"name": "合法分类", "sort_order": True}, "sort_order"),
            ({"name": "合法分类", "other": 1}, "other"),
        ]:
            with self.subTest(payload=payload):
                response = self.write(client, "post", reverse("admin_category_list"), payload)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["code"], 40001)
                self.assertIn(field, response.json()["errors"])
        self.assertEqual(Category.objects.count(), before)
        for payload, field in [({}, "body"), ({"name": "  "}, "name"), ({"sort_order": -1}, "sort_order"), ({"x": 1}, "x")]:
            with self.subTest(patch=payload):
                response = self.write(
                    client, "patch", reverse("admin_category_detail", args=[self.cat_hot.id]), payload
                )
                self.assertEqual(response.status_code, 400)
                self.assertIn(field, response.json()["errors"])
        self.cat_hot.refresh_from_db()
        self.assertEqual(self.cat_hot.name, "热菜")

    def test_admin_dish_non_object_and_malformed_json_are_400(self):
        client = self.staff_client()
        url = reverse("admin_dish_list")
        for body in ["{bad", "[]", '"text"']:
            with self.subTest(body=body):
                response = client.post(
                    url,
                    data=body,
                    content_type="application/json",
                    HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value,
                )
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["code"], 40001)
