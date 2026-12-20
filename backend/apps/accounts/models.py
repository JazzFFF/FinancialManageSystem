"""
账务模型：账户、分类、标签、流水、附件。
"""
from django.conf import settings
from django.db import models


class Account(models.Model):
    """账户：类型、初始余额、启用/停用、默认账户。"""

    TYPE_CASH = "cash"
    TYPE_BANK = "bank_card"
    TYPE_CREDIT = "credit_card"
    TYPE_OTHER = "other"
    TYPE_CHOICES = [
        (TYPE_CASH, "现金"),
        (TYPE_BANK, "银行卡"),
        (TYPE_CREDIT, "信用卡"),
        (TYPE_OTHER, "其他"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="accounts",
    )
    name = models.CharField("名称", max_length=64)
    account_type = models.CharField("类型", max_length=20, choices=TYPE_CHOICES, default=TYPE_CASH)
    initial_balance = models.DecimalField("初始余额", max_digits=14, decimal_places=2, default=0)
    is_active = models.BooleanField("启用", default=True)
    is_default = models.BooleanField("默认账户", default=False)
    remark = models.CharField("备注", max_length=256, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "accounts_account"
        ordering = ["-is_default", "created_at"]
        indexes = [models.Index(fields=["user", "is_active"])]

    def __str__(self):
        return f"{self.name}({self.get_account_type_display()})"


class Category(models.Model):
    """分类：收入/支出，预设+自定义。"""

    TYPE_INCOME = "income"
    TYPE_EXPENSE = "expense"
    TYPE_CHOICES = [
        (TYPE_INCOME, "收入"),
        (TYPE_EXPENSE, "支出"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="categories",
    )
    name = models.CharField("名称", max_length=64)
    category_type = models.CharField("类型", max_length=16, choices=TYPE_CHOICES)
    icon = models.CharField("图标", max_length=32, blank=True)
    color = models.CharField("颜色", max_length=16, blank=True)
    sort_order = models.PositiveSmallIntegerField("排序", default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "accounts_category"
        ordering = ["category_type", "sort_order", "id"]
        unique_together = [["user", "name", "category_type"]]
        indexes = [models.Index(fields=["user", "category_type"])]

    def __str__(self):
        return f"{self.name}({self.get_category_type_display()})"


class Tag(models.Model):
    """标签：多选，用于流水与筛选。"""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tags",
    )
    name = models.CharField("名称", max_length=32)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "accounts_tag"
        unique_together = [["user", "name"]]
        ordering = ["name"]

    def __str__(self):
        return self.name


class Transaction(models.Model):
    """
    流水：收入/支出/转入/转出。
    转账：两条流水，transfer_id 相同；或一条记录 type=transfer 关联两条子记录（本实现采用双流水 + transfer_id）。
    """

    TYPE_INCOME = "income"
    TYPE_EXPENSE = "expense"
    TYPE_TRANSFER_IN = "transfer_in"
    TYPE_TRANSFER_OUT = "transfer_out"
    TYPE_CHOICES = [
        (TYPE_INCOME, "收入"),
        (TYPE_EXPENSE, "支出"),
        (TYPE_TRANSFER_IN, "转入"),
        (TYPE_TRANSFER_OUT, "转出"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="transactions",
    )
    account = models.ForeignKey(
        Account,
        on_delete=models.PROTECT,
        related_name="transactions",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="transactions",
        null=True,
        blank=True,
    )  # 转账可为空
    amount = models.DecimalField("金额", max_digits=14, decimal_places=2)
    transaction_date = models.DateField("交易日期")
    transaction_type = models.CharField("类型", max_length=20, choices=TYPE_CHOICES)
    note = models.CharField("备注", max_length=500, blank=True)
    transfer_id = models.CharField("转账对ID", max_length=36, blank=True, db_index=True)  # 成对流水同值
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    tags = models.ManyToManyField(Tag, through="TransactionTag", related_name="transactions", blank=True)

    class Meta:
        db_table = "accounts_transaction"
        ordering = ["-transaction_date", "-created_at"]
        indexes = [
            models.Index(fields=["user", "transaction_date"]),
            models.Index(fields=["user", "account"]),
            models.Index(fields=["transfer_id"]),
        ]

    def __str__(self):
        return f"{self.transaction_date} {self.get_transaction_type_display()} {self.amount}"


class TransactionTag(models.Model):
    """流水-标签多对多。"""

    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE)
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE)

    class Meta:
        db_table = "accounts_transaction_tag"
        unique_together = [["transaction", "tag"]]


class Attachment(models.Model):
    """流水附件：图片或 PDF。"""

    transaction = models.ForeignKey(
        Transaction,
        on_delete=models.CASCADE,
        related_name="attachments",
    )
    file = models.FileField("文件", upload_to="attachments/%Y/%m/")
    name = models.CharField("文件名", max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "accounts_attachment"
        ordering = ["created_at"]
