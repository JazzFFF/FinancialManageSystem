"""
统一响应封装 - 所有 API 必须使用本模块返回，禁止直接 JsonResponse 或裸字典。
"""
from rest_framework.response import Response


def success_response(data=None, message: str = "操作成功", status_code: int = 200) -> Response:
    """成功响应：{ "status": "success", "data": ..., "message": "..." }"""
    payload = {"status": "success", "message": message}
    if data is not None:
        payload["data"] = data
    return Response(payload, status=status_code)


def error_response(
    error: str,
    error_code: str = "ERROR",
    status_code: int = 400,
    message: str | None = None,
) -> Response:
    """错误响应：{ "status": "error", "error": "...", "error_code": "...", "message": "..." }"""
    payload = {
        "status": "error",
        "error": error,
        "error_code": error_code,
        "message": message or error,
    }
    return Response(payload, status=status_code)


def pagination_response(
    list_data: list,
    total: int,
    page: int,
    page_size: int,
    message: str = "success",
) -> Response:
    """分页响应：{ "status": "success", "data": { "list": [], "total", "page", "page_size", "pages" } }"""
    import math
    pages = math.ceil(total / page_size) if page_size else 0
    data = {
        "list": list_data,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": pages,
    }
    return success_response(data=data, message=message)
