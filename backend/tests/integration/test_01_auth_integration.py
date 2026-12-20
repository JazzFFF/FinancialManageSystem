"""
用户与权限模块集成测试（TC-U-1-1～TC-U-7-1）。
覆盖：注册、登录、登出、资料、修改密码、角色权限、未认证401、无权限403、忘记密码预留。
"""
from django.test import TestCase, Client
from apps.users.models import User


class TestUserRegister(TestCase):
    """TC-U-1 注册."""

    def test_register_success_then_login(self):
        """TC-U-1-1: 有效邮箱与密码注册成功，且可登录."""
        r = self.client.post("/api/v1/users/register/", {"email": "new@example.com", "password": "test123456"}, content_type="application/json")
        self.assertEqual(r.status_code, 201)
        data = r.json()
        self.assertEqual(data.get("status"), "success")
        self.assertEqual(data.get("data", {}).get("email"), "new@example.com")
        r2 = self.client.post("/api/v1/users/login/", {"email": "new@example.com", "password": "test123456"}, content_type="application/json")
        self.assertEqual(r2.status_code, 200)

    def test_register_invalid_email(self):
        """TC-U-1-2: 邮箱格式非法时注册失败."""
        r = self.client.post("/api/v1/users/register/", {"email": "notanemail", "password": "test123456"}, content_type="application/json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json().get("status"), "error")

    def test_register_short_password(self):
        """TC-U-1-3: 密码不足6位时注册失败."""
        r = self.client.post("/api/v1/users/register/", {"email": "a@b.com", "password": "12345"}, content_type="application/json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json().get("status"), "error")

    def test_register_duplicate_email(self):
        """TC-U-1-4: 同一邮箱重复注册失败."""
        User.objects.create_user(email="dup@example.com", password="test123456")
        r = self.client.post("/api/v1/users/register/", {"email": "dup@example.com", "password": "test123456"}, content_type="application/json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json().get("status"), "error")


class TestUserLogin(TestCase):
    """TC-U-2 登录."""

    def test_login_success_session(self):
        """TC-U-2-1: 正确邮箱密码登录成功，Session 建立."""
        User.objects.create_user(email="logintest@example.com", password="test123456")
        r = self.client.post("/api/v1/users/login/", {"email": "logintest@example.com", "password": "test123456"}, content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json().get("status"), "success")
        r2 = self.client.get("/api/v1/users/me/")
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.json().get("data", {}).get("email"), "logintest@example.com")

    def test_login_wrong_password(self):
        """TC-U-2-2: 错误密码登录失败."""
        User.objects.create_user(email="w@example.com", password="test123456")
        r = self.client.post("/api/v1/users/login/", {"email": "w@example.com", "password": "wrong"}, content_type="application/json")
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json().get("status"), "error")


class TestUserLogout(TestCase):
    """TC-U-3 退出."""

    def test_logout_then_401(self):
        """TC-U-3-1: 退出后访问需登录接口返回401."""
        User.objects.create_user(email="logout@example.com", password="test123456")
        self.client.post("/api/v1/users/login/", {"email": "logout@example.com", "password": "test123456"}, content_type="application/json")
        self.client.post("/api/v1/users/logout/", content_type="application/json")
        r = self.client.get("/api/v1/users/me/")
        self.assertEqual(r.status_code, 401)


class TestUserRolePermission(TestCase):
    """TC-U-4 角色与权限."""

    def test_admin_can_access_user_list(self):
        """TC-U-4-1: 管理员可访问用户管理相关接口."""
        admin = User.objects.create_user(email="admin@test.com", password="test123456", role=User.ROLE_ADMIN)
        admin.is_staff = True
        admin.save()
        self.client.force_login(admin)
        r = self.client.get("/api/v1/users/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json().get("status"), "success")

    def test_finance_cannot_access_user_list(self):
        """TC-U-4-2: 财务角色访问用户管理接口返回403."""
        finance = User.objects.create_user(email="finance@test.com", password="test123456", role=User.ROLE_FINANCE)
        self.client.force_login(finance)
        r = self.client.get("/api/v1/users/")
        self.assertEqual(r.status_code, 403)
        self.assertEqual(r.json().get("status"), "error")

    def test_readonly_cannot_write(self):
        """TC-U-4-3: 只读角色调用增删改接口返回403."""
        readonly = User.objects.create_user(email="readonly@test.com", password="test123456", role=User.ROLE_READONLY)
        self.client.force_login(readonly)
        r = self.client.put("/api/v1/users/me/", {"nickname": "x"}, content_type="application/json")
        self.assertEqual(r.status_code, 403)
        r2 = self.client.post("/api/v1/users/change-password/", {"old_password": "test123456", "new_password": "new123456"}, content_type="application/json")
        self.assertEqual(r2.status_code, 403)


class TestUserProfile(TestCase):
    """TC-U-5 用户资料与修改密码."""

    def test_me_and_update_password_success(self):
        """TC-U-5-1: 查看并编辑资料；旧密码正确则修改密码成功."""
        u = User.objects.create_user(email="profile@example.com", password="test123456", nickname="old")
        self.client.force_login(u)
        r = self.client.get("/api/v1/users/me/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json().get("data", {}).get("nickname"), "old")
        r2 = self.client.put("/api/v1/users/me/", {"nickname": "new"}, content_type="application/json")
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.json().get("data", {}).get("nickname"), "new")
        r3 = self.client.post("/api/v1/users/change-password/", {"old_password": "test123456", "new_password": "newpass123"}, content_type="application/json")
        self.assertEqual(r3.status_code, 200)
        u.refresh_from_db()
        self.assertTrue(u.check_password("newpass123"))

    def test_change_password_wrong_old(self):
        """TC-U-5-2: 修改密码时旧密码错误则失败."""
        User.objects.create_user(email="pw@example.com", password="test123456")
        u = User.objects.get(email="pw@example.com")
        self.client.force_login(u)
        r = self.client.post("/api/v1/users/change-password/", {"old_password": "wrong", "new_password": "new123456"}, content_type="application/json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json().get("status"), "error")


class TestAuthRequired(TestCase):
    """TC-U-6 权限控制."""

    def test_unauthenticated_gets_401(self):
        """TC-U-6-1: 未登录访问需鉴权接口返回401."""
        r = self.client.get("/api/v1/users/me/")
        self.assertEqual(r.status_code, 401)

    def test_no_permission_gets_403(self):
        """TC-U-6-2: 无权限访问返回403及明确提示."""
        u = User.objects.create_user(email="f@test.com", password="test123456", role=User.ROLE_FINANCE)
        self.client.force_login(u)
        r = self.client.get("/api/v1/users/")
        self.assertEqual(r.status_code, 403)
        j = r.json()
        self.assertTrue("error" in j or "detail" in j)


class TestForgotPassword(TestCase):
    """TC-U-7 忘记密码预留."""

    def test_forgot_password_endpoint_available(self):
        """TC-U-7-1: 忘记密码接口可调用或预留."""
        r = self.client.post("/api/v1/users/forgot-password/", {}, content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json().get("status"), "success")
