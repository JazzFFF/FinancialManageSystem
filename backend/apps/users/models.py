"""
用户与权限模型：User（邮箱唯一、角色）、用户资料。
"""
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("必须提供邮箱")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", User.ROLE_ADMIN)
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """用户：邮箱唯一、昵称、头像、角色。"""

    ROLE_ADMIN = "admin"
    ROLE_FINANCE = "finance"
    ROLE_READONLY = "readonly"
    ROLE_CHOICES = [
        (ROLE_ADMIN, "管理员"),
        (ROLE_FINANCE, "财务"),
        (ROLE_READONLY, "只读"),
    ]

    email = models.EmailField("邮箱", unique=True)
    nickname = models.CharField("昵称", max_length=64, blank=True)
    avatar = models.ImageField("头像", upload_to="avatars/", blank=True, null=True)
    role = models.CharField("角色", max_length=16, choices=ROLE_CHOICES, default=ROLE_FINANCE)
    is_active = models.BooleanField("是否启用", default=True)
    is_staff = models.BooleanField("是否员工", default=False)
    date_joined = models.DateTimeField("加入时间", auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        db_table = "users_user"
        verbose_name = "用户"
        verbose_name_plural = "用户"

    def __str__(self):
        return self.email
