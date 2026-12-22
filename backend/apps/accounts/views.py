"""用户注册、Session 登录/退出、当前用户；沿用 Django 自带 User 与密码哈希。"""
import json

from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth import login as django_login
from django.contrib.auth import logout as django_logout
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.middleware.csrf import get_token

from takeaway_backend.api import (
    api_error,
    api_login_required,
    api_methods,
    is_admin_user,
    ok,
)

User = get_user_model()


def _serialize_user(user):
    return {
        "id": user.pk,
        "username": user.get_username(),
        "is_admin": is_admin_user(user),
    }


def _read_json_object(request):
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, api_error(400, 40001, "请求体不是有效的 JSON")
    if not isinstance(payload, dict):
        return None, api_error(400, 40001, "请求体必须是 JSON 对象")
    return payload, None


@api_methods("GET")
@csrf_exempt
@ensure_csrf_cookie
def csrf_token(request):
    """为浏览器取 CSRF Token；同时通过 Set-Cookie 写 csrftoken（不是登录凭据）。"""
    return ok({"csrf_token": get_token(request)})


@api_methods("POST")
def register(request):
    payload, error_response = _read_json_object(request)
    if error_response is not None:
        return error_response

    errors = {}
    raw_username = payload.get("username")
    username = None
    if not isinstance(raw_username, str):
        errors.setdefault("username", []).append("用户名必须是字符串")
    else:
        try:
            username = User._meta.get_field(User.USERNAME_FIELD).clean(raw_username, None)
        except ValidationError as exc:
            errors.setdefault("username", []).extend(exc.messages)

    raw_password = payload.get("password")
    password = None
    if not isinstance(raw_password, str) or not raw_password:
        errors.setdefault("password", []).append("密码必须是非空字符串")
    else:
        password = raw_password
        provisional_user = User(username=username or "")
        try:
            validate_password(password, user=provisional_user)
        except ValidationError as exc:
            errors.setdefault("password", []).extend(exc.messages)

    if errors:
        return api_error(400, 40001, "参数校验失败", errors=errors)

    if User.objects.filter(username__iexact=username).exists():
        return api_error(
            409, 40901, "用户名已存在", errors={"username": ["该用户名已被使用"]}
        )
    try:
        user = User.objects.create_user(username=username, password=password)
    except IntegrityError:
        return api_error(
            409, 40901, "用户名已存在", errors={"username": ["该用户名已被使用"]}
        )
    return ok(_serialize_user(user), message="注册成功", status=201)


@api_methods("POST")
def login_view(request):
    payload, error_response = _read_json_object(request)
    if error_response is not None:
        return error_response

    errors = {}
    username = payload.get("username")
    password = payload.get("password")
    if not isinstance(username, str) or not username.strip():
        errors.setdefault("username", []).append("用户名必须是非空字符串")
    if not isinstance(password, str) or not password:
        errors.setdefault("password", []).append("密码必须是非空字符串")
    if errors:
        return api_error(400, 40001, "参数校验失败", errors=errors)

    user = authenticate(request, username=username.strip(), password=password)
    if user is None:
        return api_error(401, 40101, "用户名或密码错误")
    django_login(request, user)
    return ok(_serialize_user(user), message="登录成功")


@api_methods("POST")
@api_login_required
def logout_view(request):
    django_logout(request)
    return ok(None, message="已退出登录")


@api_methods("GET")
@api_login_required
def me(request):
    return ok(_serialize_user(request.user))
