"""
账务业务逻辑：余额计算、记一笔、更新/删除流水、转账。
"""
import uuid
from decimal import Decimal
from django.db import transaction as db_transaction
from django.db.models import Sum, Q

from .models import Account, Category, Tag, Transaction, TransactionTag


def get_account_balance(account: Account) -> Decimal:
    """当前余额 = 初始余额 + 收入 - 支出 + 转入 - 转出。"""
    agg = (
        Transaction.objects.filter(account=account)
        .aggregate(
            income=Sum("amount", filter=Q(transaction_type=Transaction.TYPE_INCOME)),
            expense=Sum("amount", filter=Q(transaction_type=Transaction.TYPE_EXPENSE)),
            transfer_in=Sum("amount", filter=Q(transaction_type=Transaction.TYPE_TRANSFER_IN)),
            transfer_out=Sum("amount", filter=Q(transaction_type=Transaction.TYPE_TRANSFER_OUT)),
        )
    )
    income = agg.get("income") or Decimal("0")
    expense = agg.get("expense") or Decimal("0")
    transfer_in = agg.get("transfer_in") or Decimal("0")
    transfer_out = agg.get("transfer_out") or Decimal("0")
    return account.initial_balance + income - expense + transfer_in - transfer_out


def create_transaction(
    user,
    account: Account,
    category,
    amount: Decimal,
    transaction_date,
    transaction_type: str,
    note: str = "",
    tag_ids: list | None = None,
):
    """记一笔：写入流水并更新账户余额逻辑（余额由聚合计算，无需冗余更新）。"""
    from django.utils import timezone
    if isinstance(transaction_date, str):
        from datetime import datetime
        transaction_date = datetime.strptime(transaction_date[:10], "%Y-%m-%d").date()
    t = Transaction.objects.create(
        user=user,
        account=account,
        category=category,
        amount=amount,
        transaction_date=transaction_date,
        transaction_type=transaction_type,
        note=note,
    )
    if tag_ids:
        for tag_id in tag_ids:
            tag = Tag.objects.filter(user=user, pk=tag_id).first()
            if tag:
                TransactionTag.objects.get_or_create(transaction=t, tag=tag)
    return t


def update_transaction(t: Transaction, data: dict, user):
    """更新流水：仅允许改分类、金额、日期、备注、标签；改金额/日期需重算一致性。"""
    from .models import Category
    if "category_id" in data and data["category_id"]:
        cat = Category.objects.filter(user=user, pk=data["category_id"]).first()
        if cat:
            t.category = cat
    if "amount" in data:
        am = Decimal(str(data["amount"]))
        if am <= 0:
            raise ValueError("金额必须大于0")
        t.amount = am
    if "transaction_date" in data:
        from datetime import datetime
        d = data["transaction_date"]
        if isinstance(d, str):
            d = datetime.strptime(d[:10], "%Y-%m-%d").date()
        t.transaction_date = d
    if "note" in data:
        from apps.core.security_utils import sanitize_text_content
        t.note = sanitize_text_content(str(data["note"]), max_length=500)
    t.save()
    if "tag_ids" in data:
        t.transactiontag_set.all().delete()
        for tag_id in data["tag_ids"] or []:
            tag = Tag.objects.filter(user=user, pk=tag_id).first()
            if tag:
                TransactionTag.objects.create(transaction=t, tag=tag)
    return t


def delete_transaction(t: Transaction, user):
    """删除流水：软删除或硬删除并回滚余额。本实现为硬删除，余额由聚合自动正确。"""
    t.delete()


def do_transfer(user, from_account: Account, to_account: Account, amount: Decimal, note: str = ""):
    """账户间转账：产生两条流水，transfer_id 相同，事务一致。"""
    from django.utils import timezone
    today = timezone.now().date()
    tid = str(uuid.uuid4())
    with db_transaction.atomic():
        Transaction.objects.create(
            user=user,
            account=from_account,
            category=None,
            amount=amount,
            transaction_date=today,
            transaction_type=Transaction.TYPE_TRANSFER_OUT,
            note=note or "转账转出",
            transfer_id=tid,
        )
        Transaction.objects.create(
            user=user,
            account=to_account,
            category=None,
            amount=amount,
            transaction_date=today,
            transaction_type=Transaction.TYPE_TRANSFER_IN,
            note=note or "转账转入",
            transfer_id=tid,
        )
