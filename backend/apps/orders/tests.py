import copy
import json
import re
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from apps.dishes.models import Category, Dish

from .models import Order, OrderItem

User = get_user_model()
PASSWORD = "StaffPass!2026"


class OrderTestMixin:
    @classmethod
    def setUpTestData(cls):
        cls.customer = User.objects.create_user(username="order-customer", password=PASSWORD)
        cls.other = User.objects.create_user(username="order-other", password=PASSWORD)
        cls.staff = User.objects.create_user(username="order-staff", password=PASSWORD, is_staff=True)
        cls.inactive = User.objects.create_user(username="order-inactive", password=PASSWORD, is_staff=True, is_active=False)
        cls.cat = Category.objects.create(name="订单测试分类", sort_order=1)
        cls.dish = Dish.objects.create(name="招牌鸡腿饭", price=Decimal("28.50"), category=cls.cat)
        cls.dish2 = Dish.objects.create(name="豆浆", price=Decimal("12.00"), category=cls.cat)
        cls.hidden = Dish.objects.create(name="已下架测试菜", price=Decimal("5.00"), category=cls.cat, is_available=False)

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

    def payload(self, **changes):
        base = {
            "items": [{"dish_id": self.dish.id, "quantity": 2}, {"dish_id": self.dish2.id, "quantity": 1}],
            "recipient": " 林同学 ",
            "phone": "138 0000 0000",
            "address": " 校园东区 1 号楼 ",
            "remark": " 少辣 ",
        }
        base.update(changes)
        return base

    def create_order(self, client=None, user=None, **changes):
        if client is None:
            client = self.client_for(user or self.customer)
        response = self.write(client, "post", reverse("order_list"), self.payload(**changes))
        self.assertEqual(response.status_code, 201, response.content.decode("utf-8"))
        return response.json()["data"]


class OrderCreateAPITestCase(OrderTestMixin, TestCase):
    def test_login_required_for_order_collection(self):
        self.assertEqual(self.client.get(reverse("order_list")).json()["code"], 40100)
        self.assertEqual(self.client.post(reverse("order_list"), data="{}", content_type="application/json").status_code, 401)
        self.assertEqual(Order.objects.count(), 0)

    def test_authenticated_create_requires_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.customer)
        response = client.post(reverse("order_list"), data=json.dumps(self.payload()), content_type="application/json")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()["code"], 40301)
        self.assertEqual(Order.objects.count(), 0)

    def test_successful_order_is_server_priced_with_snapshots_and_timestamps(self):
        client = self.client_for(self.customer)
        response = self.write(client, "post", reverse("order_list"), self.payload())
        self.assertEqual(response.status_code, 201)
        body = response.json()
        self.assertEqual((body["code"], body["message"]), (0, "下单成功"))
        data = body["data"]
        self.assertRegex(data["order_no"], r"^TK\d{14}[0-9A-F]{6}$")
        self.assertEqual(data["user_id"], self.customer.id)
        self.assertEqual(data["username"], "order-customer")
        self.assertEqual(data["status"], "pending")
        self.assertEqual(data["total_amount"], "69.00")
        self.assertEqual((data["recipient"], data["phone"], data["address"], data["remark"]), ("林同学", "138 0000 0000", "校园东区 1 号楼", "少辣"))
        self.assertEqual([(i["dish_id"], i["dish_name"], i["unit_price"], i["quantity"], i["subtotal"]) for i in data["items"]], [(self.dish.id, "招牌鸡腿饭", "28.50", 2, "57.00"), (self.dish2.id, "豆浆", "12.00", 1, "12.00")])
        for field in ["created_at", "updated_at"]:
            self.assertTrue(data[field].endswith("Z"))
        for field in ["accepted_at", "delivering_at", "completed_at", "cancelled_at"]:
            self.assertIsNone(data[field])
        order = Order.objects.get(pk=data["id"])
        self.assertEqual(order.total_amount, Decimal("69.00"))
        self.assertEqual(order.items.count(), 2)

    def test_total_amount_cannot_be_supplied_by_client(self):
        client = self.client_for(self.customer)
        for field in ["total_amount", "total_price", "status", "user_id"]:
            with self.subTest(field=field):
                response = self.write(client, "post", reverse("order_list"), self.payload(**{field: "0.01" if "total" in field or "price" in field else "completed"}))
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["code"], 40001)
                self.assertIn(field, response.json()["errors"])
        tampered_items = self.payload()
        tampered_items["items"][0]["unit_price"] = "0.01"
        tampered_items["items"][0]["subtotal"] = "0.01"
        response = self.write(client, "post", reverse("order_list"), tampered_items)
        self.assertEqual(response.status_code, 400)
        self.assertIn("items", response.json()["errors"])
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(OrderItem.objects.count(), 0)

    def test_invalid_payloads_do_not_write_orders(self):
        client = self.client_for(self.customer)
        cases = []
        def add(name, mutate):
            value = copy.deepcopy(self.payload())
            mutate(value)
            cases.append((name, value))
        add("missing recipient", lambda p: p.pop("recipient"))
        add("empty items", lambda p: p.update(items=[]))
        add("too many items", lambda p: p.update(items=[{"dish_id": self.dish.id, "quantity": 1}] * 51))
        add("quantity zero", lambda p: p["items"][0].update(quantity=0))
        add("quantity 100", lambda p: p["items"][0].update(quantity=100))
        add("quantity bool", lambda p: p["items"][0].update(quantity=True))
        add("quantity float", lambda p: p["items"][0].update(quantity=1.5))
        add("dish id bool", lambda p: p["items"][0].update(dish_id=True))
        add("duplicate dish", lambda p: p["items"].append({"dish_id": self.dish.id, "quantity": 1}))
        add("bad phone", lambda p: p.update(phone="call-me"))
        add("short phone", lambda p: p.update(phone="12345"))
        add("blank recipient", lambda p: p.update(recipient="   "))
        add("remark too long", lambda p: p.update(remark="x" * 501))
        add("missing dish", lambda p: p.update(items=[{"dish_id": 999999, "quantity": 1}]))
        add("unavailable dish", lambda p: p.update(items=[{"dish_id": self.hidden.id, "quantity": 1}]))
        add("string quantity", lambda p: p["items"][0].update(quantity="2"))
        for name, value in cases:
            with self.subTest(name=name):
                response = self.write(client, "post", reverse("order_list"), value)
                self.assertEqual(response.status_code, 400, response.content.decode("utf-8"))
                self.assertEqual(response.json()["code"], 40001)
                self.assertEqual(Order.objects.count(), 0)
                self.assertEqual(OrderItem.objects.count(), 0)

    def test_invalid_json_and_non_object_rejected(self):
        client = self.client_for(self.customer)
        for body in ["{bad-json", "[]", '"text"']:
            with self.subTest(body=body):
                response = client.post(reverse("order_list"), data=body, content_type="application/json", HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["code"], 40001)
        self.assertEqual(Order.objects.count(), 0)

    def test_history_uses_price_and_name_snapshots_not_live_dish(self):
        client = self.client_for(self.customer)
        original = self.create_order(client)
        self.dish.name = "改名后的鸡腿饭"
        self.dish.price = Decimal("40.00")
        self.dish.save(update_fields=["name", "price"])
        old = client.get(reverse("order_detail", args=[original["id"]])).json()["data"]
        self.assertEqual(old["total_amount"], "69.00")
        first = next(item for item in old["items"] if item["dish_id"] == self.dish.id)
        self.assertEqual((first["dish_name"], first["unit_price"], first["subtotal"]), ("招牌鸡腿饭", "28.50", "57.00"))
        newer = self.create_order(client)
        self.assertEqual(newer["total_amount"], "92.00")
        first_new = next(item for item in newer["items"] if item["dish_id"] == self.dish.id)
        self.assertEqual((first_new["dish_name"], first_new["unit_price"], first_new["subtotal"]), ("改名后的鸡腿饭", "40.00", "80.00"))

    def test_referenced_dishes_are_protected_from_deletion(self):
        client = self.client_for(self.customer)
        order = self.create_order(client)
        admin = self.client_for(self.staff)
        url = reverse("admin_dish_detail", args=[self.dish.id])
        response = self.write(admin, "delete", url)
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json()["code"], 40903)
        self.assertIn("id", response.json()["errors"])
        self.assertTrue(Dish.objects.filter(pk=self.dish.id).exists())
        self.assertEqual(Order.objects.get(pk=order["id"]).items.count(), 2)
        # 可安全下架但仍保留下单时的快照。
        self.assertEqual(self.write(admin, "patch", url, {"is_available": False}).status_code, 200)
        self.assertEqual(client.get(reverse("order_detail", args=[order["id"]])).status_code, 200)


class OrderAccessAndListAPITestCase(OrderTestMixin, TestCase):
    def test_users_only_list_and_inspect_their_own_orders(self):
        first = self.create_order(user=self.customer)
        second = self.create_order(user=self.other, recipient="另一位同学", items=[{"dish_id": self.dish2.id, "quantity": 2}])
        a = self.client_for(self.customer, csrf=False)
        b = self.client_for(self.other, csrf=False)
        mine = a.get(reverse("order_list")).json()["data"]
        theirs = b.get(reverse("order_list")).json()["data"]
        self.assertEqual((mine["total"], mine["page"], mine["page_size"]), (1, 1, 10))
        self.assertEqual([o["id"] for o in mine["items"]], [first["id"]])
        self.assertEqual([o["id"] for o in theirs["items"]], [second["id"]])
        self.assertEqual(theirs["items"][0]["total_amount"], "24.00")
        self.assertEqual(a.get(reverse("order_detail", args=[second["id"]])).status_code, 404)
        self.assertEqual(b.get(reverse("order_detail", args=[first["id"]])).status_code, 404)
        self.assertEqual(a.get(reverse("order_detail", args=[999999])).json()["code"], 40410)

    def test_other_user_cannot_cancel_or_confirm(self):
        order = self.create_order(user=self.customer)
        other = self.client_for(self.other)
        for action in ["cancel", "confirm"]:
            response = self.write(other, "post", reverse("order_" + action, args=[order["id"]]))
            self.assertEqual(response.status_code, 404)
            self.assertEqual(response.json()["code"], 40410)
        self.assertEqual(Order.objects.get(pk=order["id"]).status, "pending")

    def test_filters_and_pagination_are_validated(self):
        client = self.client_for(self.customer)
        first = self.create_order(client)
        second = self.create_order(client)
        read = self.client_for(self.customer, csrf=False)
        page = read.get(reverse("order_list"), {"page": 2, "page_size": 1}).json()["data"]
        self.assertEqual((page["total"], page["page"], page["page_size"], len(page["items"])), (2, 2, 1, 1))
        self.assertEqual(page["items"][0]["id"], first["id"])
        cancelled = self.write(client, "post", reverse("order_cancel", args=[second["id"]])).json()["data"]
        self.assertEqual(cancelled["status"], "cancelled")
        self.assertEqual(read.get(reverse("order_list"), {"status": "cancelled"}).json()["data"]["total"], 1)
        for params in [{"status": "paid"}, {"page": "0"}, {"page_size": "101"}]:
            with self.subTest(params=params):
                response = read.get(reverse("order_list"), params)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["code"], 40001)

    def test_list_methods_are_restricted(self):
        client = self.client_for(self.customer, csrf=False)
        response = client.put(reverse("order_list"))
        self.assertEqual(response.status_code, 405)
        self.assertEqual(response.json()["code"], 40501)


class OrderOwnerStateMachineAPITestCase(OrderTestMixin, TestCase):
    def test_owner_can_cancel_only_pending(self):
        client = self.client_for(self.customer)
        order = self.create_order(client)
        response = self.write(client, "post", reverse("order_cancel", args=[order["id"]]))
        self.assertEqual(response.status_code, 200)
        cancelled = response.json()["data"]
        self.assertEqual(cancelled["status"], "cancelled")
        self.assertTrue(cancelled["cancelled_at"].endswith("Z"))
        self.assertIsNone(cancelled["accepted_at"])
        for action in ["cancel", "confirm"]:
            response = self.write(client, "post", reverse("order_" + action, args=[order["id"]]))
            self.assertEqual(response.status_code, 409)
            self.assertEqual(response.json()["code"], 40910)
        self.assertEqual(Order.objects.get(pk=order["id"]).status, "cancelled")

    def test_owner_cannot_confirm_before_delivery_and_can_after_delivery(self):
        owner = self.client_for(self.customer)
        order = self.create_order(owner)
        early = self.write(owner, "post", reverse("order_confirm", args=[order["id"]]))
        self.assertEqual(early.status_code, 409)
        admin = self.client_for(self.staff)
        self.assertEqual(self.write(admin, "post", reverse("admin_order_accept", args=[order["id"]])).json()["data"]["status"], "accepted")
        self.assertEqual(self.write(admin, "post", reverse("admin_order_deliver", args=[order["id"]])).json()["data"]["status"], "delivering")
        self.assertEqual(self.write(owner, "post", reverse("order_confirm", args=[order["id"]])).status_code, 200)
        done = Order.objects.get(pk=order["id"])
        self.assertEqual(done.status, "completed")
        self.assertIsNotNone(done.completed_at)
        self.assertIsNotNone(done.accepted_at)
        self.assertIsNotNone(done.delivering_at)
        self.assertIsNone(done.cancelled_at)
        for action in ["cancel", "confirm"]:
            response = self.write(owner, "post", reverse("order_" + action, args=[order["id"]]))
            self.assertEqual(response.status_code, 409)
            self.assertEqual(response.json()["code"], 40910)

    def test_order_cancel_and_confirm_require_csrf(self):
        order = self.create_order(user=self.customer)
        no_csrf = Client(enforce_csrf_checks=True)
        no_csrf.force_login(self.customer)
        for action in ["order_cancel", "order_confirm"]:
            response = no_csrf.post(reverse(action, args=[order["id"]]))
            self.assertEqual(response.status_code, 403)
            self.assertEqual(response.json()["code"], 40301)
        self.assertEqual(Order.objects.get(pk=order["id"]).status, "pending")


class AdminOrderAPITestCase(OrderTestMixin, TestCase):
    def test_authorization_applies_to_all_admin_order_endpoints(self):
        order = self.create_order(user=self.customer)
        for url in [reverse("admin_order_list"), reverse("admin_order_detail", args=[order["id"]])]:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 401)
            self.assertEqual(response.json()["code"], 40100)
        self.assertEqual(self.client.post(reverse("admin_order_accept", args=[order["id"]])).status_code, 401)
        inactive = self.client_for(self.inactive, csrf=False)
        self.assertEqual(inactive.get(reverse("admin_order_list")).status_code, 401)
        normal = self.client_for(self.customer)
        for method, url in [("get", reverse("admin_order_list")), ("get", reverse("admin_order_detail", args=[order["id"]])), ("post", reverse("admin_order_accept", args=[order["id"]]))]:
            response = self.write(normal, method, url) if method == "post" else getattr(normal, method)(url)
            self.assertEqual(response.status_code, 403)
            self.assertEqual(response.json()["code"], 40300)
        self.assertEqual(Order.objects.get(pk=order["id"]).status, "pending")
        self.assertEqual(self.write(normal, "get", reverse("admin_order_accept", args=[order["id"]])).status_code, 405)

    def test_full_admin_fulfilment_happy_path(self):
        order = self.create_order(user=self.customer)
        admin = self.client_for(self.staff)
        listing = admin.get(reverse("admin_order_list")).json()["data"]
        self.assertEqual([o["id"] for o in listing["items"]], [order["id"]])
        self.assertEqual(admin.get(reverse("admin_order_detail", args=[order["id"]])).json()["data"]["order_no"], order["order_no"])
        accepted = self.write(admin, "post", reverse("admin_order_accept", args=[order["id"]]))
        self.assertEqual((accepted.status_code, accepted.json()["data"]["status"]), (200, "accepted"))
        self.assertTrue(accepted.json()["data"]["accepted_at"].endswith("Z"))
        early_complete = self.write(admin, "post", reverse("admin_order_complete", args=[order["id"]]))
        self.assertEqual(early_complete.status_code, 409)
        self.assertEqual(early_complete.json()["code"], 40910)
        again = self.write(admin, "post", reverse("admin_order_accept", args=[order["id"]]))
        self.assertEqual(again.status_code, 409)
        delivering = self.write(admin, "post", reverse("admin_order_deliver", args=[order["id"]]))
        self.assertEqual(delivering.status_code, 200)
        self.assertEqual(delivering.json()["data"]["status"], "delivering")
        completed = self.write(admin, "post", reverse("admin_order_complete", args=[order["id"]]))
        self.assertEqual(completed.status_code, 200)
        self.assertEqual(completed.json()["data"]["status"], "completed")
        self.assertTrue(completed.json()["data"]["completed_at"].endswith("Z"))
        for action in ["accept", "deliver", "complete", "cancel"]:
            response = self.write(admin, "post", reverse("admin_order_" + action, args=[order["id"]]))
            self.assertEqual(response.status_code, 409)
            self.assertEqual(response.json()["code"], 40910)

    def test_admin_can_cancel_only_pending_and_cannot_revive_terminal(self):
        order = self.create_order(user=self.customer)
        admin = self.client_for(self.staff)
        cancelled = self.write(admin, "post", reverse("admin_order_cancel", args=[order["id"]]))
        self.assertEqual(cancelled.status_code, 200)
        self.assertEqual(cancelled.json()["data"]["status"], "cancelled")
        self.assertTrue(cancelled.json()["data"]["cancelled_at"].endswith("Z"))
        for action in ["accept", "deliver", "complete", "cancel"]:
            response = self.write(admin, "post", reverse("admin_order_" + action, args=[order["id"]]))
            self.assertEqual(response.status_code, 409)
        accepted_order = self.create_order(user=self.customer)
        self.assertEqual(self.write(admin, "post", reverse("admin_order_accept", args=[accepted_order["id"]])).status_code, 200)
        response = self.write(admin, "post", reverse("admin_order_cancel", args=[accepted_order["id"]]))
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json()["code"], 40910)

    def test_admin_order_writes_need_csrf(self):
        order = self.create_order(user=self.customer)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.staff)
        for i, action in enumerate(["accept", "deliver", "complete", "cancel"]):
            response = client.post(reverse("admin_order_" + action, args=[order["id"]]))
            self.assertEqual(response.status_code, 403)
            self.assertEqual(response.json()["code"], 40301)
        self.assertEqual(Order.objects.get(pk=order["id"]).status, "pending")

    def test_admin_list_filters_and_bad_status(self):
        first = self.create_order(user=self.customer)
        second = self.create_order(user=self.other, recipient="李同学", phone="0591-12345678")
        admin = self.client_for(self.staff)
        self.assertEqual(self.write(admin, "post", reverse("admin_order_cancel", args=[second["id"]])).status_code, 200)
        for params, expected in [({"status": "pending"}, [first["id"]]), ({"status": "cancelled"}, [second["id"]]), ({"keyword": "李同学"}, [second["id"]]), ({"keyword": "order-customer"}, [first["id"]]), ({"keyword": first["order_no"]}, [first["id"]])]:
            with self.subTest(params=params):
                body = admin.get(reverse("admin_order_list"), params).json()["data"]
                self.assertEqual([o["id"] for o in body["items"]], expected)
        self.assertEqual(admin.get(reverse("admin_order_list"), {"status": "paid"}).status_code, 400)
        self.assertEqual(self.write(admin, "post", reverse("admin_order_accept", args=[999999])).json()["code"], 40410)
        self.assertEqual(admin.get(reverse("admin_order_detail", args=[999999])).json()["code"], 40410)

    def test_admin_missing_order_returns_json_404(self):
        admin = self.client_for(self.staff)
        response = self.write(admin, "post", reverse("admin_order_accept", args=[999999]))
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["code"], 40410)
