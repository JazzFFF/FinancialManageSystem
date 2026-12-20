"""
C-4 预设分类：为指定用户或所有用户创建默认收支分类。
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.accounts.models import Category

User = get_user_model()

DEFAULT_EXPENSE = ["餐饮", "交通", "购物", "医疗", "教育", "娱乐", "住房", "其他支出"]
DEFAULT_INCOME = ["工资", "奖金", "投资", "兼职", "其他收入"]


class Command(BaseCommand):
    help = "为用户创建默认收支分类（C-4 预设分类初始化）"

    def add_arguments(self, parser):
        parser.add_argument("--user-id", type=int, help="指定用户 ID，不传则给所有用户创建")

    def handle(self, *args, **options):
        user_id = options.get("user_id")
        if user_id:
            users = User.objects.filter(pk=user_id)
        else:
            users = User.objects.all()
        created = 0
        for user in users:
            for i, name in enumerate(DEFAULT_EXPENSE):
                _, c = Category.objects.get_or_create(user=user, name=name, category_type=Category.TYPE_EXPENSE, defaults={"sort_order": i})
                if c:
                    created += 1
            for i, name in enumerate(DEFAULT_INCOME):
                _, c = Category.objects.get_or_create(user=user, name=name, category_type=Category.TYPE_INCOME, defaults={"sort_order": i})
                if c:
                    created += 1
        self.stdout.write(self.style.SUCCESS(f"已创建/跳过，本次新增 {created} 条分类"))
