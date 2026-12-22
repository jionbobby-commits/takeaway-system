import json
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from takeaway_backend.api import is_admin_user

User = get_user_model()


class AuthAPITestCase(TestCase):
    strong_password = "StrongPass!2026"
    other_password = "AnotherGood!2026"

    def post_json(self, client, name, payload):
        return client.post(reverse(name), data=json.dumps(payload), content_type="application/json")

    def csrf_client(self):
        client = Client(enforce_csrf_checks=True)
        response = client.get(reverse("auth_csrf"))
        self.assertEqual(response.status_code, 200)
        return client, response.json()["data"]["csrf_token"]

    def create_user(self, username="student1", password=None, **extra):
        return User.objects.create_user(
            username=username, password=password or self.strong_password, **extra
        )

    def test_health_keeps_day1_contract(self):
        response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(
            response.json(),
            {"status": "ok", "message": "Takeaway System Backend Running"},
        )

    def test_register_success_hashes_password_and_does_not_login(self):
        response = self.post_json(
            self.client,
            "auth_register",
            {"username": "student1", "password": self.strong_password},
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(response.json()["code"], 0)
        data = response.json()["data"]
        self.assertEqual(data["username"], "student1")
        self.assertIs(data["is_admin"], False)

        user = User.objects.get(username="student1")
        self.assertEqual(data["id"], user.id)
        self.assertNotEqual(user.password, self.strong_password)
        self.assertNotIn(self.strong_password, user.password)
        self.assertGreater(len(user.password.split("$")), 3)
        self.assertTrue(user.check_password(self.strong_password))
        self.assertFalse(user.check_password("wrong password"))

        me_response = self.client.get(reverse("auth_me"))
        self.assertEqual(me_response.status_code, 401)
        self.assertEqual(me_response.json()["code"], 40100)

    def test_register_ignores_privilege_fields(self):
        response = self.post_json(
            self.client,
            "auth_register",
            {
                "username": "student1",
                "password": self.strong_password,
                "is_staff": True,
                "is_superuser": True,
                "is_admin": True,
            },
        )
        self.assertEqual(response.status_code, 201)
        self.assertIs(response.json()["data"]["is_admin"], False)
        user = User.objects.get(username="student1")
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_duplicate_username_case_insensitive(self):
        self.create_user(username="StudentOne", password=self.other_password)
        response = self.post_json(
            self.client,
            "auth_register",
            {"username": "studentone", "password": self.strong_password},
        )
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json()["code"], 40901)
        self.assertIn("username", response.json()["errors"])
        self.assertEqual(User.objects.filter(username__iexact="studentone").count(), 1)

    def test_weak_password_and_missing_fields_rejected(self):
        weak = self.post_json(
            self.client, "auth_register", {"username": "freshuser", "password": "12345678"}
        )
        self.assertEqual(weak.status_code, 400)
        self.assertEqual(weak.json()["code"], 40001)
        self.assertIn("password", weak.json()["errors"])
        self.assertFalse(User.objects.filter(username="freshuser").exists())

        missing = self.post_json(self.client, "auth_register", {"username": "freshuser"})
        self.assertEqual(missing.status_code, 400)
        self.assertIn("password", missing.json()["errors"])

        too_short = self.post_json(
            self.client, "auth_register", {"username": "freshuser", "password": "abc"}
        )
        self.assertEqual(too_short.status_code, 400)

    def test_malformed_json_and_non_object_rejected(self):
        bad = self.client.post(
            reverse("auth_register"), data="{not-json", content_type="application/json"
        )
        self.assertEqual(bad.status_code, 400)
        self.assertEqual(bad.json()["code"], 40001)
        array = self.client.post(
            reverse("auth_register"), data=json.dumps(["student1"]), content_type="application/json"
        )
        self.assertEqual(array.status_code, 400)
        array_as_login = self.post_json(self.client, "auth_login", [])
        self.assertEqual(array_as_login.status_code, 400)

    def test_login_wrong_password_or_unknown_user_same_generic_error(self):
        self.create_user()
        for username, password in [("student1", "WrongPass!2026"), ("nobody", "WrongPass!2026")]:
            response = self.post_json(
                self.client, "auth_login", {"username": username, "password": password}
            )
            self.assertEqual(response.status_code, 401)
            self.assertEqual(response.json(), {"code": 40101, "message": "用户名或密码错误"})
        self.assertNotIn(settings.SESSION_COOKIE_NAME, self.client.cookies)

    def test_login_me_logout_cycle(self):
        user = self.create_user()
        bad_request = self.post_json(self.client, "auth_login", {"username": user.username, "password": ""})
        self.assertEqual(bad_request.status_code, 400)
        self.assertIn("password", bad_request.json()["errors"])

        login_response = self.post_json(
            self.client, "auth_login", {"username": "student1", "password": self.strong_password}
        )
        self.assertEqual(login_response.status_code, 200)
        data = login_response.json()["data"]
        self.assertEqual(
            {"id": user.id, "username": "student1", "is_admin": False}, data
        )
        self.assertIn(settings.SESSION_COOKIE_NAME, self.client.cookies)

        me_response = self.client.get(reverse("auth_me"))
        self.assertEqual(me_response.status_code, 200)
        self.assertEqual(me_response.json()["data"], data)

        session_key = self.client.cookies[settings.SESSION_COOKIE_NAME].value
        self.assertTrue(Session.objects.filter(session_key=session_key).exists())
        logout_response = self.client.post(reverse("auth_logout"))
        self.assertEqual(logout_response.status_code, 200)
        self.assertEqual(logout_response.json(), {"code": 0, "message": "已退出登录", "data": None})
        self.assertFalse(Session.objects.filter(session_key=session_key).exists())
        after = self.client.get(reverse("auth_me"))
        self.assertEqual(after.status_code, 401)
        self.assertEqual(after.json()["code"], 40100)

    def test_logout_anonymous_is_unauthorized(self):
        response = self.client.post(reverse("auth_logout"))
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["code"], 40100)

    def test_admin_role_comes_from_active_staff_or_superuser(self):
        cases = [
            ("normal", {"is_staff": False, "is_superuser": False}, False, 200),
            ("staff", {"is_staff": True, "is_superuser": False}, True, 200),
            ("superuser", {"is_staff": False, "is_superuser": True}, True, 200),
            ("inactive_staff", {"is_staff": True, "is_active": False}, False, 401),
        ]
        for username, flags, expected_admin, me_status in cases:
            with self.subTest(username=username):
                user = self.create_user(username=username, **flags)
                self.assertIs(is_admin_user(user), expected_admin)
                client = Client()
                if not user.is_active:
                    # 直接建立 session 以模拟“登录后被停用”的账号。
                    client.force_login(user)
                else:
                    login_response = self.post_json(
                        client,
                        "auth_login",
                        {"username": username, "password": self.strong_password},
                    )
                    self.assertEqual(login_response.status_code, 200)
                    self.assertIs(login_response.json()["data"]["is_admin"], expected_admin)
                me_response = client.get(reverse("auth_me"))
                self.assertEqual(me_response.status_code, me_status)
                if me_status == 200:
                    self.assertIs(me_response.json()["data"]["is_admin"], expected_admin)

    def test_inactive_user_cannot_log_in(self):
        self.create_user(username="disabled", is_active=False)
        response = self.post_json(
            self.client,
            "auth_login",
            {"username": "disabled", "password": self.strong_password},
        )
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["code"], 40101)

    def test_method_not_allowed_is_json_with_allow_header(self):
        response = self.client.get(reverse("auth_login"))
        self.assertEqual(response.status_code, 405)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(response.json()["code"], 40501)
        self.assertEqual(response["Allow"], "POST")

    def test_unknown_api_route_is_json_404(self):
        response = self.client.get("/api/v1/not-a-real-route/")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(response.json()["code"], 40400)

    @override_settings(DEBUG=True)
    def test_unknown_api_route_is_still_json_404_when_debug_is_on(self):
        response = self.client.get("/api/v1/not-a-real-route/")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(response.json(), {"code": 40400, "message": "接口不存在"})

    @override_settings(DEBUG=False)
    def test_unhandled_exception_becomes_json_500_without_leaking_detail(self):
        self.create_user()
        self.client.force_login(User.objects.get(username="student1"))
        with patch("apps.accounts.views._serialize_user", side_effect=RuntimeError("private-debug-detail")):
            with self.assertLogs("takeaway_backend.middleware", level="ERROR"):
                response = self.client.get(reverse("auth_me"))
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(response.json(), {"code": 50001, "message": "服务器内部错误"})
        self.assertNotIn("private-debug-detail", response.content.decode())

    def test_csrf_token_endpoint_and_write_enforcement(self):
        client, token = self.csrf_client()
        self.assertTrue(token)
        # Django deliberately returns a masked form of the cookie secret; compare behavior, not raw equality.
        self.assertIn("csrftoken", client.cookies)
        self.assertTrue(client.cookies["csrftoken"].value)

        payload = {"username": "student1", "password": self.strong_password}
        blocked = self.post_json(client, "auth_register", payload)
        self.assertEqual(blocked.status_code, 403)
        self.assertEqual(blocked["Content-Type"], "application/json")
        self.assertEqual(blocked.json()["code"], 40301)
        self.assertFalse(User.objects.filter(username="student1").exists())

        allowed = client.post(
            reverse("auth_register"),
            data=json.dumps(payload),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(allowed.status_code, 201)

    def test_csrf_enforced_for_login_logout_and_me_post(self):
        self.create_user()
        client, token = self.csrf_client()
        payload = {"username": "student1", "password": self.strong_password}
        blocked_login = self.post_json(client, "auth_login", payload)
        self.assertEqual(blocked_login.status_code, 403)
        self.assertEqual(blocked_login.json()["code"], 40301)

        login_response = client.post(
            reverse("auth_login"),
            data=json.dumps(payload),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(login_response.status_code, 200)
        client.cookies["csrftoken"]  # 登录会轮换 CSRF cookie，重新读取。
        rotated_token = client.cookies["csrftoken"].value
        self.assertNotEqual(token, rotated_token)
        self.assertEqual(client.get(reverse("auth_me")).status_code, 200)

        no_token_logout = client.post(reverse("auth_logout"))
        self.assertEqual(no_token_logout.status_code, 403)
        self.assertEqual(no_token_logout.json()["code"], 40301)
        self.assertEqual(client.get(reverse("auth_me")).status_code, 200)

        ok_logout = client.post(reverse("auth_logout"), HTTP_X_CSRFTOKEN=rotated_token)
        self.assertEqual(ok_logout.status_code, 200)
        self.assertEqual(client.get(reverse("auth_me")).status_code, 401)

        # CSRF is checked before view authentication/method dispatch.
        me_post_without_token = client.post(reverse("auth_me"))
        self.assertEqual(me_post_without_token.status_code, 403)
        self.assertEqual(me_post_without_token.json()["code"], 40301)
        csrf_after_logout = client.cookies["csrftoken"].value
        me_post = client.post(reverse("auth_me"), HTTP_X_CSRFTOKEN=csrf_after_logout)
        self.assertEqual(me_post.status_code, 405)
        self.assertEqual(me_post.json()["code"], 40501)
        self.assertEqual(me_post["Allow"], "GET")
