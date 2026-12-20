"""
统一异常处理：将 DRF 的 PermissionDenied/NotAuthenticated 转为统一响应格式。
"""
from rest_framework.views import exception_handler
from rest_framework.exceptions import NotAuthenticated, PermissionDenied


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None
    if isinstance(exc, NotAuthenticated):
        response.data = {"status": "error", "error": "未认证", "error_code": "UNAUTHENTICATED", "message": str(exc.detail)}
        response.status_code = 401
    elif isinstance(exc, PermissionDenied):
        response.data = {"status": "error", "error": "权限不足", "error_code": "PERMISSION_DENIED", "message": str(exc.detail)}
        response.status_code = 403
    return response
