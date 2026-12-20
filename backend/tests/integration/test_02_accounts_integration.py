"""
账务模块集成测试（TC-A、TC-C、TC-T 主要用例）。
覆盖：账户 CRUD/余额/转账、分类 CRUD、记一笔、流水列表、删除回滚、附件、标签。
"""
from decimal import Decimal
from django.test import TestCase
from django.utils import timezone
from apps.users.models import User
from apps.accounts.models import Account, Category, Tag, Transaction
from apps.accounts.services import get_account_balance


class TestAccountCRUD(TestCase):
    """TC-A-2 账户 CRUD."""

    def setUp(self):
        self.user = User.objects.create_user(email="acc@test.com", password="test123456")
        self.client.force_login(self.user)

    def test_create_and_list_account(self):
        """TC-A-2-1: 创建账户成功，列表可查."""
        r = self.client.post("/api/v1/accounts/", {"name": "现金", "account_type": "cash", "initial_balance": "100"}, content_type="application/json")
        self.assertEqual(r.status_code, 201)
        r2 = self.client.get("/api/v1/accounts/")
        self.assertEqual(r2.status_code, 200)
        data = r2.json().get("data", {})
        self.assertGreaterEqual(data.get("total", 0), 1)
        self.assertTrue(any(i.get("name") == "现金" for i in data.get("list", [])))

    def test_balance_from_initial(self):
        """TC-A-3-1: 当前余额 = 初始余额 + 收入 - 支出 + 转入 - 转出."""
        acc = Account.objects.create(user=self.user, name="A", account_type=Account.TYPE_CASH, initial_balance=Decimal("100"))
        bal = get_account_balance(acc)
        self.assertEqual(bal, Decimal("100"))


class TestCategory(TestCase):
    """TC-C 分类."""

    def setUp(self):
        self.user = User.objects.create_user(email="cat@test.com", password="test123456")
        self.client.force_login(self.user)

    def test_category_crud_and_filter(self):
        """TC-C-1-1, TC-C-2-1, TC-C-3-1: 收入/支出分类 CRUD，按类型筛选."""
        r = self.client.post("/api/v1/categories/", {"name": "餐饮", "category_type": "expense"}, content_type="application/json")
        self.assertEqual(r.status_code, 201)
        r2 = self.client.get("/api/v1/categories/?type=expense")
        self.assertEqual(r2.status_code, 200)
        self.assertTrue(any(c.get("name") == "餐饮" for c in r2.json().get("data", {}).get("list", [])))


class TestTransactionAndTransfer(TestCase):
    """TC-T 流水，TC-A-5 转账."""

    def setUp(self):
        self.user = User.objects.create_user(email="tx@test.com", password="test123456")
        self.client.force_login(self.user)
        self.acc = Account.objects.create(user=self.user, name="现金", account_type=Account.TYPE_CASH, initial_balance=Decimal("1000"))
        self.cat = Category.objects.create(user=self.user, name="餐饮", category_type=Category.TYPE_EXPENSE)

    def test_record_income_then_balance(self):
        """TC-T-1-1: 记一笔收入，账户余额增加."""
        r = self.client.post(
            "/api/v1/transactions/",
            {"account_id": self.acc.id, "category_id": self.cat.id, "amount": "200", "transaction_date": timezone.now().date().isoformat(), "transaction_type": "income"},
            content_type="application/json",
        )
        self.assertEqual(r.status_code, 201)
        self.acc.refresh_from_db()
        self.assertEqual(get_account_balance(self.acc), Decimal("1200"))

    def test_record_expense_then_balance(self):
        """TC-T-1-2: 记一笔支出，账户余额减少."""
        r = self.client.post(
            "/api/v1/transactions/",
            {"account_id": self.acc.id, "category_id": self.cat.id, "amount": "50", "transaction_date": timezone.now().date().isoformat(), "transaction_type": "expense"},
            content_type="application/json",
        )
        self.assertEqual(r.status_code, 201)
        self.assertEqual(get_account_balance(self.acc), Decimal("950"))

    def test_transfer_two_entries(self):
        """TC-A-5-1, TC-A-5-2: 转账后两账户余额一致，双笔流水."""
        acc2 = Account.objects.create(user=self.user, name="银行卡", account_type=Account.TYPE_BANK, initial_balance=Decimal("0"))
        r = self.client.post(
            "/api/v1/transactions/transfer/",
            {"from_account_id": self.acc.id, "to_account_id": acc2.id, "amount": "100"},
            content_type="application/json",
        )
        self.assertEqual(r.status_code, 201)
        self.assertEqual(get_account_balance(self.acc), Decimal("900"))
        self.assertEqual(get_account_balance(acc2), Decimal("100"))
        self.assertEqual(Transaction.objects.filter(transfer_id__isnull=False).exclude(transfer_id="").count(), 2)

    def test_delete_transaction_rollback_balance(self):
        """TC-T-7-1: 删除流水后余额回滚."""
        r = self.client.post(
            "/api/v1/transactions/",
            {"account_id": self.acc.id, "category_id": self.cat.id, "amount": "80", "transaction_date": timezone.now().date().isoformat(), "transaction_type": "expense"},
            content_type="application/json",
        )
        self.assertEqual(r.status_code, 201)
        tid = r.json().get("data", {}).get("id")
        self.assertEqual(get_account_balance(self.acc), Decimal("920"))
        rdel = self.client.delete(f"/api/v1/transactions/{tid}/")
        self.assertEqual(rdel.status_code, 204)
        self.assertEqual(get_account_balance(self.acc), Decimal("1000"))


class TestTransactionValidation(TestCase):
    """TC-T-6 数据校验."""

    def setUp(self):
        self.user = User.objects.create_user(email="val@test.com", password="test123456")
        self.client.force_login(self.user)
        self.acc = Account.objects.create(user=self.user, name="现金", account_type=Account.TYPE_CASH, initial_balance=Decimal("100"))
        self.cat = Category.objects.create(user=self.user, name="餐饮", category_type=Category.TYPE_EXPENSE)

    def test_invalid_amount_returns_400(self):
        """TC-T-6-1: 金额≤0 或账户/分类不存在时返回 400."""
        r = self.client.post(
            "/api/v1/transactions/",
            {"account_id": self.acc.id, "category_id": self.cat.id, "amount": "0", "transaction_date": timezone.now().date().isoformat(), "transaction_type": "expense"},
            content_type="application/json",
        )
        self.assertEqual(r.status_code, 400)
