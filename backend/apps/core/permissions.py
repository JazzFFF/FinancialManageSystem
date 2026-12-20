"""
权限基类：角色校验（管理员、财务、只读）。与 docs/开发约束与规范.md、安全开发规范 一致。
"""
from rest_framework.permissions import BasePermission


class IsAdminUser(BasePermission):
    """仅管理员可访问（用户管理等）。"""

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and (
            getattr(request.user, "role", None) == "admin" or request.user.is_superuser
        )


class IsFinanceOrAdmin(BasePermission):
    """财务或管理员可写；只读仅允许 GET/HEAD/OPTIONS。"""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        role = getattr(request.user, "role", None)
        return role in ("admin", "finance") or request.user.is_superuser


class IsReadonlyBlockWrite(BasePermission):
    """只读角色禁止写操作（POST/PUT/PATCH/DELETE），返回 403。"""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True
        role = getattr(request.user, "role", None)
        if role == "readonly":
            return False
        return True
