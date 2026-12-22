import json

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from apps.dishes.models import Category, Dish, Tag
from apps.orders.models import Order

User = get_user_model()
PASSWORD = "StaffPass!2026"


class AdminUsersAndStatsAPITestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.customer = User.objects.create_user(username="panel-customer", password=PASSWORD)
        cls.customer2 = User.objects.create_user(username="panel-second", password=PASSWORD)
        cls.staff = User.objects.create_user(username="panel-staff", password=PASSWORD, is_staff=True)
        cls.inactive = User.objects.create_user(username="panel-inactive", password=PASSWORD, is_staff=True, is_active=False)
        cls.superuser = User.objects.create_user(username="panel-root", password=PASSWORD, is_staff=True, is_superuser=True)
        cls.root2 = User.objects.create_user(username="panel-root-two", password=PASSWORD, is_staff=True, is_superuser=True)
        cls.cat1 = Category.objects.create(name="用户统计热菜", sort_order=1)
        cls.cat2 = Category.objects.create(name="用户统计主食", sort_order=2)
        cls.tag1 = Tag.objects.create(name="用户统计招牌")
        cls.tag2 = Tag.objects.create(name="用户统计少油")
        cls.dish1 = Dish.objects.create(name="用户统计测试菜一", price="18.00", category=cls.cat1)
        cls.dish1.tags.add(cls.tag1, cls.tag2)
        cls.dish2 = Dish.objects.create(name="用户统计测试菜二", price="9.00", category=cls.cat2)
        Order.objects.create(user=cls.customer, order_no="TKSTATS0001", total_amount="18.00", recipient="甲", phone="13800000000", address="测试地址一", status=Order.PENDING)
        Order.objects.create(user=cls.customer2, order_no="TKSTATS0002", total_amount="9.00", recipient="乙", phone="13800000001", address="测试地址二", status=Order.COMPLETED)
        Order.objects.create(user=cls.customer2, order_no="TKSTATS0003", total_amount="9.00", recipient="乙", phone="13800000001", address="测试地址二", status=Order.PENDING)

    def client_for(self, user, csrf=True):
        client = Client(enforce_csrf_checks=csrf)
        if csrf:
            token = client.get(reverse("auth_csrf")).json()["data"]["csrf_token"]
            response = client.post(reverse("auth_login"), data=json.dumps({"username": user.username, "password": PASSWORD}), content_type="application/json", HTTP_X_CSRFTOKEN=token)
            self.assertEqual(response.status_code, 200)
        else:
            client.force_login(user)
        return client

    def send(self, client, method, url, payload=None):
        kwargs = {"HTTP_X_CSRFTOKEN": client.cookies["csrftoken"].value}
        if payload is not None:
            kwargs.update(data=json.dumps(payload), content_type="application/json")
        return getattr(client, method)(url, **kwargs)

    def test_anonymous_normal_and_inactive_staff_are_rejected(self):
        list_url = reverse("admin_user_list")
        detail_url = reverse("admin_user_detail", args=[self.customer.id])
        for url in [list_url, detail_url, reverse("admin_stats")]:
            self.assertEqual(self.client.get(url).status_code, 401)
        self.assertEqual(self.client.get(list_url).json()["code"], 40100)
        normal = self.client_for(self.customer)
        for url in [list_url, detail_url, reverse("admin_stats")]:
            response = normal.get(url)
            self.assertEqual(response.status_code, 403)
            self.assertEqual(response.json()["code"], 40300)
        self.assertEqual(self.send(normal, "patch", detail_url, {"is_active": False}).status_code, 403)
        self.assertTrue(User.objects.get(pk=self.customer.id).is_active)
        inactive = self.client_for(self.inactive, csrf=False)
        self.assertEqual(inactive.get(list_url).status_code, 401)

    def test_staff_list_is_paginated_ordered_and_has_no_sensitive_fields(self):
        client = self.client_for(self.staff, csrf=False)
        response = client.get(reverse("admin_user_list"))
        self.assertEqual(response.status_code, 200)
        data = response.json()["data"]
        self.assertEqual((data["total"], data["page"], data["page_size"]), (User.objects.count(), 1, 10))
        expected_keys = {"id", "username", "is_active", "is_admin", "is_staff", "is_superuser", "date_joined"}
        for item in data["items"]:
            self.assertEqual(set(item), expected_keys)
            self.assertNotIn("password", json.dumps(item).lower())
            self.assertTrue(item["date_joined"].endswith("Z"))
        by_name = {item["username"]: item for item in data["items"]}
        self.assertEqual((by_name["panel-staff"]["is_admin"], by_name["panel-customer"]["is_admin"], by_name["panel-inactive"]["is_admin"]), (True, False, False))
        self.assertTrue(by_name["panel-root"]["is_superuser"])
        second = client.get(reverse("admin_user_list"), {"page": 2, "page_size": 2}).json()["data"]
        self.assertEqual((second["total"], second["page"], second["page_size"], len(second["items"])), (User.objects.count(), 2, 2, 2))
        self.assertEqual(second["items"][0]["id"], User.objects.order_by("id")[2].id)
        self.assertEqual(client.get(reverse("admin_user_list"), {"page": "0"}).status_code, 400)
        self.assertEqual(client.get(reverse("admin_user_list"), {"page_size": "101"}).status_code, 400)

    def test_keyword_search_and_detail_never_expose_password(self):
        client = self.client_for(self.staff, csrf=False)
        found = client.get(reverse("admin_user_list"), {"keyword": "PANEL-STAFF"}).json()["data"]
        self.assertEqual(found["total"], 1)
        self.assertEqual(found["items"][0]["username"], "panel-staff")
        empty = client.get(reverse("admin_user_list"), {"keyword": "no-such-user-name"}).json()["data"]
        self.assertEqual(empty["total"], 0)
        response = client.get(reverse("admin_user_detail", args=[self.customer.id]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"]["username"], "panel-customer")
        self.assertNotIn("password", response.json()["data"])
        missing = client.get(reverse("admin_user_detail", args=[999999]))
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(missing.json()["code"], 40405)

    def test_administrator_can_deactivate_and_reactivate_normal_user(self):
        admin = self.client_for(self.staff)
        url = reverse("admin_user_detail", args=[self.customer.id])
        off = self.send(admin, "patch", url, {"is_active": False})
        self.assertEqual(off.status_code, 200)
        self.assertEqual((off.json()["data"]["is_active"], off.json()["data"]["is_admin"]), (False, False))
        self.customer.refresh_from_db()
        self.assertFalse(self.customer.is_active)
        login = self.client.post(reverse("auth_login"), data=json.dumps({"username": "panel-customer", "password": PASSWORD}), content_type="application/json")
        self.assertEqual(login.status_code, 401)
        on = self.send(admin, "patch", url, {"is_active": True})
        self.assertEqual(on.status_code, 200)
        self.assertTrue(on.json()["data"]["is_active"])
        login = self.client.post(reverse("auth_login"), data=json.dumps({"username": "panel-customer", "password": PASSWORD}), content_type="application/json")
        self.assertEqual(login.status_code, 200)

    def test_patch_accepts_only_a_real_boolean_is_active(self):
        admin = self.client_for(self.staff)
        url = reverse("admin_user_detail", args=[self.customer.id])
        for payload in [{}, {"is_active": 0}, {"is_active": 1}, {"is_active": "false"}, {"is_active": None}, {"is_active": False, "is_staff": True}, {"is_superuser": True}]:
            with self.subTest(payload=str(payload)):
                response = self.send(admin, "patch", url, payload)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["code"], 40001)
                self.assertIn("is_active", response.json()["errors"])
        self.customer.refresh_from_db()
        self.assertTrue(self.customer.is_active)
        self.assertFalse(self.customer.is_staff)
        self.assertFalse(self.customer.is_superuser)

    def test_staff_cannot_deactivate_self(self):
        admin = self.client_for(self.staff)
        response = self.send(admin, "patch", reverse("admin_user_detail", args=[self.staff.id]), {"is_active": False})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["code"], 40001)
        self.assertTrue(User.objects.get(pk=self.staff.id).is_active)

    def test_non_superuser_cannot_modify_superuser_but_superuser_can(self):
        admin = self.client_for(self.staff)
        response = self.send(admin, "patch", reverse("admin_user_detail", args=[self.superuser.id]), {"is_active": False})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()["code"], 40300)
        self.assertTrue(User.objects.get(pk=self.superuser.id).is_active)
        root = self.client_for(self.superuser)
        other = self.send(root, "patch", reverse("admin_user_detail", args=[self.root2.id]), {"is_active": False})
        self.assertEqual(other.status_code, 200)
        self.assertFalse(User.objects.get(pk=self.root2.id).is_active)
        self_off = self.send(root, "patch", reverse("admin_user_detail", args=[self.superuser.id]), {"is_active": False})
        self.assertEqual(self_off.status_code, 400)
        self.assertTrue(User.objects.get(pk=self.superuser.id).is_active)

    def test_admin_user_patch_requires_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.staff)
        response = client.patch(reverse("admin_user_detail", args=[self.customer.id]), data=json.dumps({"is_active": False}), content_type="application/json")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()["code"], 40301)
        self.assertTrue(User.objects.get(pk=self.customer.id).is_active)

    def test_dashboard_counts_are_exact_and_safe(self):
        client = self.client_for(self.staff, csrf=False)
        response = client.get(reverse("admin_stats"))
        self.assertEqual(response.status_code, 200)
        data = response.json()["data"]
        self.assertEqual(set(data), {"dishes", "categories", "tags", "orders", "users", "pending_orders"})
        self.assertEqual(data["dishes"], Dish.objects.count())
        self.assertEqual(data["categories"], Category.objects.count())
        self.assertEqual(data["tags"], Tag.objects.count())
        self.assertEqual(data["orders"], Order.objects.count())
        self.assertEqual(data["users"], User.objects.count())
        self.assertEqual(data["pending_orders"], Order.objects.filter(status="pending").count())
        self.assertEqual((data["dishes"], data["categories"], data["tags"], data["orders"], data["users"], data["pending_orders"]), (2, 2, 2, 3, 6, 2))

    def test_admin_users_collection_is_get_only(self):
        client = self.client_for(self.staff)
        response = self.send(client, "post", reverse("admin_user_list"), {"username": "should-not-be-created"})
        self.assertEqual(response.status_code, 405)
        self.assertEqual(response.json()["code"], 40501)
        self.assertFalse(User.objects.filter(username="should-not-be-created").exists())
