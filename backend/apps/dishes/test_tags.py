import json

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .models import Category, Dish, Tag

User = get_user_model()
PASSWORD = "StaffPass!2026"


class TagPublicAPITestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.cat = Category.objects.create(name="热菜", sort_order=1)
        cls.vegetarian = Tag.objects.create(name="素食")
        cls.signature = Tag.objects.create(name="招牌菜")
        cls.dish1 = Dish.objects.create(name="素炒时蔬", price="12.00", category=cls.cat)
        cls.dish1.tags.set([cls.vegetarian, cls.signature])
        cls.dish2 = Dish.objects.create(name="宫保鸡丁", price="28.00", category=cls.cat)
        cls.dish2.tags.add(cls.signature)

    def test_tag_list_is_paginated_ordered_and_public(self):
        response = self.client.get(reverse("tag_list"), {"page_size": 1})
        self.assertEqual(response.status_code, 200)
        data = response.json()["data"]
        self.assertEqual((data["total"], data["page"], data["page_size"]), (2, 1, 1))
        self.assertEqual(data["items"], [{"id": self.vegetarian.id, "name": "素食"}])
        second = self.client.get(reverse("tag_list"), {"page": 2, "page_size": 1}).json()["data"]["items"]
        self.assertEqual(second[0]["name"], "招牌菜")

    def test_dish_returns_real_tag_objects_and_filters_through_relations(self):
        detail = self.client.get(reverse("dish_detail", args=[self.dish1.id])).json()["data"]
        self.assertEqual(detail["tags"], [{"id": self.vegetarian.id, "name": "素食"}, {"id": self.signature.id, "name": "招牌菜"}])
        listing = self.client.get(reverse("dish_list"), {"tag_id": self.signature.id}).json()["data"]
        self.assertEqual(listing["total"], 2)
        self.assertEqual({item["name"] for item in listing["items"]}, {"素炒时蔬", "宫保鸡丁"})
        one = self.client.get(reverse("dish_list"), {"tag_id": self.vegetarian.id}).json()["data"]
        self.assertEqual([item["name"] for item in one["items"]], ["素炒时蔬"])

    def test_invalid_tag_filter_and_pagination_rejected(self):
        for params in [{"tag_id": "abc"}, {"tag_id": "0"}, {"tag_id": "1 OR 1=1"}, {"page_size": "101"}, {"page": "0"}]:
            with self.subTest(params=params):
                response = self.client.get(reverse("dish_list"), params)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["code"], 40001)

    def test_tags_keep_full_existing_dish_fields(self):
        detail = self.client.get(reverse("dish_detail", args=[self.dish2.id])).json()["data"]
        self.assertEqual(detail["price"], "28.00")
        self.assertEqual(detail["category_id"], self.cat.id)
        self.assertEqual([tag["name"] for tag in detail["tags"]], ["招牌菜"])


class AdminTagAPITestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.normal = User.objects.create_user(username="tag-normal", password=PASSWORD)
        cls.staff = User.objects.create_user(username="tag-staff", password=PASSWORD, is_staff=True)
        cls.inactive = User.objects.create_user(username="tag-inactive", password=PASSWORD, is_staff=True, is_active=False)
        cls.cat = Category.objects.create(name="主食", sort_order=1)
        cls.tag = Tag.objects.create(name="招牌菜")
        cls.dish = Dish.objects.create(name="炒饭", price="16.00", category=cls.cat)
        cls.dish.tags.add(cls.tag)

    def client_for(self, user, csrf=True):
        client = Client(enforce_csrf_checks=csrf)
        if csrf:
            token = client.get(reverse("auth_csrf")).json()["data"]["csrf_token"]
            response = client.post(reverse("auth_login"), data=json.dumps({"username": user.username, "password": PASSWORD}), content_type="application/json", HTTP_X_CSRFTOKEN=token)
            self.assertEqual(response.status_code, 200)
        else:
            client.force_login(user)
        return client

    def write(self, client, method, url, payload=None):
        kwargs = {"HTTP_X_CSRFTOKEN": client.cookies["csrftoken"].value}
        if payload is not None:
            kwargs.update(data=json.dumps(payload), content_type="application/json")
        return getattr(client, method)(url, **kwargs)

    def test_anonymous_and_normal_cannot_read_or_mutate_tags(self):
        for url in [reverse("admin_tag_list"), reverse("admin_tag_detail", args=[self.tag.id])]:
            self.assertEqual(self.client.get(url).status_code, 401)
        normal = self.client_for(self.normal)
        self.assertEqual(normal.get(reverse("admin_tag_list")).status_code, 403)
        self.assertEqual(self.write(normal, "post", reverse("admin_tag_list"), {"name": "越权"}).json()["code"], 40300)
        self.assertEqual(self.write(normal, "patch", reverse("admin_tag_detail", args=[self.tag.id]), {"name": "越权"}).json()["code"], 40300)
        self.assertEqual(self.write(normal, "delete", reverse("admin_tag_detail", args=[self.tag.id])).status_code, 403)
        self.assertTrue(Tag.objects.filter(pk=self.tag.pk).exists())

    def test_inactive_staff_is_denied(self):
        client = self.client_for(self.inactive, csrf=False)
        response = client.get(reverse("admin_tag_list"))
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["code"], 40100)

    def test_staff_can_list_tags(self):
        client = self.client_for(self.staff, csrf=False)
        response = client.get(reverse("admin_tag_list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"]["items"], [{"id": self.tag.id, "name": "招牌菜"}])

    def test_tag_writes_need_csrf(self):
        client = self.client_for(self.staff)
        no_token = Client(enforce_csrf_checks=True)
        no_token.cookies = client.cookies.copy()
        cases = [("post", reverse("admin_tag_list"), {"name": "CSRF新标签"}), ("patch", reverse("admin_tag_detail", args=[self.tag.id]), {"name": "CSRF改名"}), ("delete", reverse("admin_tag_detail", args=[self.tag.id]), None)]
        for method, url, payload in cases:
            with self.subTest(method=method):
                kwargs = {"HTTP_X_CSRFTOKEN": "invalid-token"}
                if payload is not None:
                    kwargs.update(data=json.dumps(payload), content_type="application/json")
                response = getattr(client, method)(url, **kwargs)
                self.assertEqual(response.status_code, 403)
                self.assertEqual(response.json()["code"], 40301)
        self.assertEqual(Tag.objects.get(pk=self.tag.pk).name, "招牌菜")

    def test_create_trims_and_duplicate_is_case_insensitive(self):
        client = self.client_for(self.staff)
        response = self.write(client, "post", reverse("admin_tag_list"), {"name": "  新品尝鲜  "})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["data"]["name"], "新品尝鲜")
        for name in ["新品尝鲜", "招牌菜"]:
            with self.subTest(name=name):
                response = self.write(client, "post", reverse("admin_tag_list"), {"name": name.swapcase() if name == "招牌菜" else name})
                self.assertEqual(response.status_code, 409)
                self.assertEqual(response.json()["code"], 40904)

    def test_tag_input_validation_and_unknown_fields(self):
        client = self.client_for(self.staff)
        for payload in [{}, {"name": ""}, {"name": "   "}, {"name": 123}, {"name": "x" * 51}, {"name": "x", "is_staff": True}]:
            with self.subTest(payload=str(payload)[:40]):
                response = self.write(client, "post", reverse("admin_tag_list"), payload)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["code"], 40001)

    def test_patch_get_delete_and_missing(self):
        client = self.client_for(self.staff)
        detail_url = reverse("admin_tag_detail", args=[self.tag.id])
        self.assertEqual(self.write(client, "patch", detail_url, {"name": "  招牌推荐  "}).json()["data"]["name"], "招牌推荐")
        self.assertEqual(client.get(detail_url).json()["data"], {"id": self.tag.id, "name": "招牌推荐"})
        self.assertEqual(self.write(client, "patch", detail_url, {}).status_code, 400)
        self.assertEqual(self.write(client, "patch", detail_url, {"name": "招牌推荐"}).status_code, 200)
        deleted = self.write(client, "delete", detail_url)
        self.assertEqual(deleted.status_code, 200)
        self.assertFalse(Tag.objects.filter(pk=self.tag.id).exists())
        self.assertTrue(Dish.objects.filter(pk=self.dish.id).exists())
        self.assertEqual(list(self.dish.tags.all()), [])
        missing = self.write(client, "get", detail_url)
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.json()["code"], 40403)

    def test_dish_tag_ids_are_validated_atomically(self):
        client = self.client_for(self.staff)
        before = Dish.objects.count()
        bad_values = ["招牌菜", [True], [0], [self.tag.id, self.tag.id], [999999], list(range(1, 102))]
        for value in bad_values:
            with self.subTest(value=str(value)[:50]):
                response = self.write(client, "post", reverse("admin_dish_list"), {"name": "无效标签菜", "price": "12.00", "tag_ids": value})
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["code"], 40001)
                self.assertIn("tag_ids", response.json()["errors"])
        self.assertEqual(Dish.objects.count(), before)

    def test_dish_create_patch_clear_tags_and_persist_through_public(self):
        client = self.client_for(self.staff)
        another = self.write(client, "post", reverse("admin_tag_list"), {"name": "辣" }).json()["data"]
        created = self.write(client, "post", reverse("admin_dish_list"), {"name": "水煮肉片", "price": "32.5", "category_id": self.cat.id, "tag_ids": [self.tag.id, another["id"]]})
        self.assertEqual(created.status_code, 201)
        dish = created.json()["data"]
        self.assertEqual(dish["price"], "32.50")
        self.assertEqual({tag["name"] for tag in dish["tags"]}, {"招牌菜", "辣"})
        public = self.client.get(reverse("dish_detail", args=[dish["id"]])).json()["data"]
        self.assertEqual({tag["name"] for tag in public["tags"]}, {"招牌菜", "辣"})
        detail_url = reverse("admin_dish_detail", args=[dish["id"]])
        updated = self.write(client, "patch", detail_url, {"tag_ids": [another["id"]]})
        self.assertEqual([tag["name"] for tag in updated.json()["data"]["tags"]], ["辣"])
        cleared = self.write(client, "patch", detail_url, {"tag_ids": []})
        self.assertEqual(cleared.json()["data"]["tags"], [])
        self.assertEqual(self.write(client, "patch", detail_url, {"is_available": False}).json()["data"]["is_available"], False)
        self.assertTrue(self.client.get(reverse("dish_detail", args=[dish["id"]])).json()["data"]["is_available"] is False)
