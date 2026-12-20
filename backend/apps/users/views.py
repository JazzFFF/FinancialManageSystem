"""
用户：注册、登录、登出、资料、修改密码、忘记密码预留。
"""
import logging
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated

from apps.core.response_utils import success_response, error_response, pagination_response
from apps.core.models import AuditLog
from apps.core.permissions import IsAdminUser, IsReadonlyBlockWrite
from .models import User

logger = logging.getLogger(__name__)


def _audit(user, action: str, params: dict | None = None):
    try:
        AuditLog.objects.create(user=user, action=action, params=params or {})
    except Exception as e:
        logger.warning("审计日志写入失败: %s", e)


@api_view(["POST"])
@permission_classes([AllowAny])
@csrf_exempt
@require_http_methods(["POST"])
def register(request):
    """U-1 用户注册：邮箱+密码，格式与强度校验。"""
    try:
        email = (request.data.get("email") or "").strip()
        password = request.data.get("password") or ""

        if not email:
            return error_response("邮箱不能为空", "INVALID_EMAIL", 400)
        if not password or len(password) < 6:
            return error_response("密码至少6位", "PASSWORD_TOO_SHORT", 400)

        # 简单邮箱格式
        if "@" not in email or "." not in email.split("@")[-1]:
            return error_response("邮箱格式不正确", "INVALID_EMAIL", 400)

        if User.objects.filter(email__iexact=email).exists():
            return error_response("该邮箱已注册", "EMAIL_EXISTS", 400)

        user = User.objects.create_user(email=email, password=password)
        _audit(user, "register", {"email": email})
        return success_response(
            data={"id": user.id, "email": user.email},
            message="注册成功",
            status_code=201,
        )
    except Exception as e:
        logger.error("注册失败: %s", e, exc_info=True)
        return error_response("注册失败", "REGISTER_ERROR", 500)


@api_view(["POST"])
@permission_classes([AllowAny])
@csrf_exempt
@require_http_methods(["POST"])
def login_view(request):
    """U-2 用户登录：邮箱+密码，建立 Session。"""
    try:
        from django.contrib.auth import authenticate

        email = (request.data.get("email") or "").strip()
        password = request.data.get("password") or ""

        if not email or not password:
            return error_response("邮箱和密码不能为空", "MISSING_CREDENTIALS", 400)

        user = authenticate(request, username=email, password=password)
        if user is None:
            return error_response("邮箱或密码错误", "LOGIN_FAILED", 401)
        if not user.is_active:
            return error_response("账号已禁用", "ACCOUNT_DISABLED", 403)

        auth_login(request, user)
        _audit(user, "login", {"email": email})
        return success_response(
            data={"id": user.id, "email": user.email, "nickname": user.nickname, "role": user.role},
            message="登录成功",
        )
    except Exception as e:
        logger.error("登录失败: %s", e, exc_info=True)
        return error_response("登录失败", "LOGIN_ERROR", 500)


@api_view(["GET"])
@permission_classes([IsAuthenticated, IsAdminUser])
def user_list(request):
    """U-4 用户列表：仅管理员可访问。"""
    try:
        qs = User.objects.all().order_by("-date_joined")
        total = qs.count()
        page = max(1, int(request.GET.get("page", 1)))
        page_size = min(100, max(1, int(request.GET.get("page_size", 20))))
        offset = (page - 1) * page_size
        items = qs[offset : offset + page_size]
        data_list = [
            {"id": u.id, "email": u.email, "nickname": u.nickname or "", "role": u.role, "is_active": u.is_active}
            for u in items
        ]
        return pagination_response(data_list, total, page, page_size)
    except Exception as e:
        logger.error("用户列表失败: %s", e, exc_info=True)
        return error_response("获取失败", "LIST_ERROR", 500)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
@csrf_exempt
@require_http_methods(["POST"])
def logout_view(request):
    """U-3 退出登录：清除 Session。"""
    try:
        _audit(request.user, "logout", {})
        auth_logout(request)
        return success_response(message="已退出登录")
    except Exception as e:
        logger.error("退出失败: %s", e, exc_info=True)
        return error_response("退出失败", "LOGOUT_ERROR", 500)


@api_view(["GET", "PUT", "PATCH"])
@permission_classes([IsAuthenticated, IsReadonlyBlockWrite])
@csrf_exempt
def me_or_update(request):
    """U-5 当前用户资料：GET 只读，PUT/PATCH 更新昵称/头像。"""
    u = request.user
    if request.method == "GET":
        return success_response(
            data={
                "id": u.id,
                "email": u.email,
                "nickname": u.nickname or "",
                "avatar": u.avatar.url if u.avatar else None,
                "role": u.role,
            }
        )
    try:
        if "nickname" in request.data:
            from apps.core.security_utils import sanitize_text_content

            u.nickname = sanitize_text_content(str(request.data["nickname"]), max_length=64)
        if "avatar" in request.data and request.data["avatar"]:
            u.avatar = request.data["avatar"]
        u.save()
        return success_response(
            data={"id": u.id, "email": u.email, "nickname": u.nickname, "role": u.role},
            message="更新成功",
        )
    except Exception as e:
        logger.error("资料更新失败: %s", e, exc_info=True)
        return error_response("更新失败", "UPDATE_ERROR", 500)


@api_view(["POST"])
@permission_classes([IsAuthenticated, IsReadonlyBlockWrite])
@csrf_exempt
@require_http_methods(["POST"])
def change_password(request):
    """U-5 修改密码：需验证旧密码。"""
    try:
        old_password = request.data.get("old_password") or ""
        new_password = request.data.get("new_password") or ""

        if not old_password or not new_password:
            return error_response("请提供旧密码和新密码", "MISSING_PASSWORD", 400)
        if len(new_password) < 6:
            return error_response("新密码至少6位", "PASSWORD_TOO_SHORT", 400)

        if not request.user.check_password(old_password):
            return error_response("旧密码错误", "OLD_PASSWORD_WRONG", 400)

        request.user.set_password(new_password)
        request.user.save()
        _audit(request.user, "change_password", {})
        return success_response(message="密码已修改")
    except Exception as e:
        logger.error("修改密码失败: %s", e, exc_info=True)
        return error_response("修改失败", "CHANGE_PASSWORD_ERROR", 500)


@api_view(["POST"])
@permission_classes([AllowAny])
@csrf_exempt
@require_http_methods(["POST"])
def forgot_password(request):
    """U-7 忘记密码/重置密码：预留接口。"""
    return success_response(
        data={"message": "重置密码接口已预留，请对接邮箱验证与 SMTP 后使用"},
        message="请通过邮箱验证重置密码",
    )
