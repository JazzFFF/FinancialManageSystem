"""
创建测试账号：test@example.com / test123456、admin@example.com / test123456。
用于开发或 exe 环境人工验证；README 中注明执行方式。
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()

TEST_USER_EMAIL = "test@example.com"
TEST_USER_PASSWORD = "test123456"
ADMIN_USER_EMAIL = "admin@example.com"
ADMIN_USER_PASSWORD = "test123456"


class Command(BaseCommand):
    help = "创建测试用户与管理员账号（test@example.com / admin@example.com，密码 test123456）"

    def handle(self, *args, **options):
        for email, password, role, label in [
            (TEST_USER_EMAIL, TEST_USER_PASSWORD, User.ROLE_FINANCE, "测试用户(财务)"),
            (ADMIN_USER_EMAIL, ADMIN_USER_PASSWORD, User.ROLE_ADMIN, "测试管理员"),
        ]:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={"role": role, "nickname": email.split("@")[0], "is_staff": role == User.ROLE_ADMIN},
            )
            if created:
                user.set_password(password)
                user.save()
                self.stdout.write(self.style.SUCCESS(f"已创建 {label}: {email}"))
            else:
                user.set_password(password)
                user.save()
                self.stdout.write(self.style.WARNING(f"已重置 {label} 密码: {email}"))
        self.stdout.write(self.style.SUCCESS("完成。请使用上述邮箱与密码 test123456 登录。"))
