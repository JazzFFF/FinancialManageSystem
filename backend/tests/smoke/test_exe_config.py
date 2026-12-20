"""
阶段九 exe 配置自检：在 config.settings.exe 下请求 /api/v1/users/me/，断言非 500。
需使用: python manage.py test tests.smoke.test_exe_config --settings=config.settings.exe
"""
from django.test import TestCase, Client


class TestExeConfig(TestCase):
    """exe 配置下 API 可响应（401 未登录或 200 已登录）。"""

    def test_exe_config_responds(self):
        """GET /api/v1/users/me/ 应返回 401 或 200（非 500）。"""
        client = Client()
        r = client.get("/api/v1/users/me/")
        self.assertIn(r.status_code, (200, 401), f"Expected 200 or 401, got {r.status_code}")
